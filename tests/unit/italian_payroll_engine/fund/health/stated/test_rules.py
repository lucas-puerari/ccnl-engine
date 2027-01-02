"""Employer rates fill gaps without changing amounts already fixed by a CCNL."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.fund.health.stated.inputs import FundRate, FundRateBase
from italian_payroll_engine.fund.health.stated.rules import with_stated_rates
from italian_payroll_engine.types import present

_FUNDS = {
    f.code: f for f in load_ccnl("commercio-confcommercio").parameters.health_funds
}
_RATE = FundRate(Decimal("0.012"), Decimal("0.001"), FundRateBase.MONTHLY_PAY)


def test_a_stated_rate_sets_both_shares_and_the_base_without_a_date_limit() -> None:
    """The employer's 1.2% and worker's 0.1% apply to gross pay."""
    code = "ascom_covelco"
    employer = EmployerProfile(headcount=Headcount(20), fund_rates={code: _RATE})

    (fund,), issues = with_stated_rates((_FUNDS[code],), employer)

    assert issues == ()
    assert (fund.code, fund.rate_base) == (code, "monthly_pay")
    er = present(present(fund.employer).rate)
    worker = present(present(fund.employee).rate)
    for day in (date.min, date(2026, 3, 1), date.max):
        assert (er.value_at(day), worker.value_at(day)) == (
            Decimal("0.012"),
            Decimal("0.001"),
        )


def test_an_unstated_rate_omits_only_that_fund_and_does_not_block() -> None:
    """Fondo Est has its own amount; only Ascom Covelco requires an employer rate."""
    fixed = _FUNDS["fondo_est"]
    employer = EmployerProfile(headcount=Headcount(20))

    funds, (issue,) = with_stated_rates((_FUNDS["ascom_covelco"], fixed), employer)

    assert funds == (fixed,)
    assert (issue.code, issue.fact, issue.blocks) == (
        "contractual_fund_rate_unknown",
        "fund_rates",
        False,
    )
    assert "ascom_covelco" in issue.message
    assert "EmployerProfile.fund_rates" in issue.message
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.FACT
    assert issue.capability == "contractual_funds"


def test_a_printed_rate_excludes_the_share_not_due_from_a_member() -> None:
    """Logistica art. 66 c. 5 and the FAI note: 3.1% less 0.6% is 2.5%."""
    (fasc,) = (
        fund
        for fund in load_ccnl("logistica-trasporto-confetra").parameters.health_funds
        if fund.code == "fasc"
    )
    employer = EmployerProfile(
        headcount=Headcount(20), options={"fund_association_share": "not_due"}
    )

    (fund,), issues = with_stated_rates((fasc,), employer)

    assert issues == ()
    rate = present(present(fund.employer).rate)
    assert rate.value_at(date(2026, 3, 1)) == Decimal("0.025")


@pytest.mark.parametrize("code", ["fondo_est", "ebt"])
def test_a_printed_amount_cannot_be_overridden(code: str) -> None:
    """The caller must omit an employer rate when national terms supply one."""
    employer = EmployerProfile(headcount=Headcount(20), fund_rates={code: _RATE})

    with pytest.raises(InvalidInputError) as error:
        with_stated_rates((_FUNDS[code],), employer)

    assert (error.value.field, error.value.feature) == (
        "EmployerProfile.fund_rates",
        "employer",
    )
    assert str(error.value) == f"the CCNL prints the amount of {code}: state no rate"
