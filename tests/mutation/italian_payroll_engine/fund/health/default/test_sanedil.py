"""Sanedil, the national health fund of the Edilizia ANCE operai and impiegati.

Level 2, Milano, March 2026.  Operaio, 160 hours: 0.60% of the minimo, the
ex contingenza and the EDR of the hours, (7.56 + 2.99 + 0.06)
x 160 = 1,697.60, plus the indennità territoriale 1.35 x 160 = 216.00:
1,913.60 x 0.60% = 11.48, and the INPS solidarity 10% of it, 1.15.  On 100
hours the floor of 120 hours: (1,834.07 / 173 + 1.35) x 120 = 1,434.19,
8.61 and 0.86.  Impiegato: 0.26% of minimo, contingenza, EDR and premio di
produzione 215.94, 2,050.01 x 0.26% = 5.33 and 0.53.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.fund.health.default.policies import (
    BY_DEFAULT,
    by_default,
    default_notice,
)
from italian_payroll_engine.fund.health.models import ContractualFund, FundAmount
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    PaidHolidayDays,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_repository
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult


def _run(
    *,
    impiegato: bool = False,
    hours: Decimal = Decimal(160),
    funds: frozenset[str] | None = None,
    run: PayrollRun | None = None,
    holidays: PaidHolidayDays | None = None,
    ended_on: date | None = None,
) -> PeriodResult:
    return ENGINE.calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, 3),
            payment_date=date(2026, 12, 18) if run else date(2026, 3, 27),
            employment=Employment(
                ccnl_id="edilizia-ance-impiegati" if impiegato else "edilizia-ance",
                level_code="2",
                category=WorkerCategory.IMPIEGATO
                if impiegato
                else WorkerCategory.OPERAIO,
                seniority=SeniorityFact.since(
                    date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                roles=frozenset(),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
                employment_period=EmploymentPeriod(date(2020, 1, 1), ended_on),
            ),
            employer=EmployerProfile(
                provincial_pay_element=False,
                headcount=Headcount(10),
                contractual_funds=funds,
            ),
            facts=PeriodFacts(
                ordinary_hours_worked=None if impiegato else ContributableHours(hours),
                paid_holiday_days=holidays,
                work_province="IT-MI",
                presence_days=20,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )


def _sanedil(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("sanedil_")
    }


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


@pytest.mark.census("edilizia-ance")
def test_the_operaio_share_and_its_solidarity() -> None:
    """0.60% of 1,913.60 and 10% of it, paid by default with a notice."""
    result = _run()

    assert _sanedil(result) == {"er": Decimal("11.48"), "solidarity": Decimal("1.15")}
    (notice,) = [i for i in result.issues if i.code == BY_DEFAULT]
    assert not notice.blocks
    assert notice.fact == "contractual_funds"
    assert "sanedil" in notice.message
    assert "contractual_funds_unknown" not in _codes(result)


@pytest.mark.census("edilizia-ance")
def test_the_floor_of_120_hours() -> None:
    """100 hours are read as 120 of the full-time hourly elements."""
    assert _sanedil(_run(hours=Decimal(100))) == {
        "er": Decimal("8.61"),
        "solidarity": Decimal("0.86"),
    }


def test_an_hour_short_of_the_floor() -> None:
    """119 hours and no festività are read as 120: 8.61, not 8.53."""
    assert _sanedil(_run(hours=Decimal(119)))["er"] == Decimal("8.61")


def test_the_hours_with_the_festivita_reach_the_floor() -> None:
    """112 hours and one festività of 8 are 120 paid hours: no floor.

    (7.56 + 2.99 + 0.06) x 120 = 1,273.20 and 1.35 x 112 =
    151.20 of territorial: 1,424.40 x 0.60% = 8.55; the floor would read
    120 hours of the territorial too, 8.61.
    """
    result = _run(hours=Decimal(112), holidays=PaidHolidayDays(1))

    assert _sanedil(result)["er"] == Decimal("8.55")


@pytest.mark.census("edilizia-ance-impiegati")
def test_the_impiegato_share() -> None:
    """0.26% of 2,050.01 and 10% of it."""
    assert _sanedil(_run(impiegato=True)) == {
        "er": Decimal("5.33"),
        "solidarity": Decimal("0.53"),
    }


def test_the_impiegato_share_on_the_extra_months() -> None:
    """The tredicesima pays the same elements: Sanedil is due on it."""
    result = _run(impiegato=True, run=PayrollRun.thirteenth(2026, 12))

    assert set(_sanedil(result)) == {"er", "solidarity"}


def test_the_impiegato_share_on_the_termination_ratei() -> None:
    """Ended on 31 March: the ratei of both extra months bear the rate.

    Three of the tredicesima and nine of the quattordicesima (July to
    March): 2,050.01 x (1 + 12 / 12) = 4,100.02 x 0.26% = 10.66 and 10%.
    """
    result = _run(impiegato=True, ended_on=date(2026, 3, 31))

    assert _sanedil(result) == {"er": Decimal("10.66"), "solidarity": Decimal("1.07")}


def test_the_operaio_share_ignores_the_termination_ratei() -> None:
    """Sanedil of the operai is not due on the extra months: 11.48 still."""
    result = _run(ended_on=date(2026, 3, 31))

    assert _sanedil(result) == {"er": Decimal("11.48"), "solidarity": Decimal("1.15")}


def test_an_employer_stating_its_funds_without_sanedil_pays_none() -> None:
    """Named, it is paid without a notice; left out, not paid."""
    named = _run(funds=frozenset({"sanedil"}))
    left_out = _run(funds=frozenset())

    assert _sanedil(named) == {"er": Decimal("11.48"), "solidarity": Decimal("1.15")}
    assert BY_DEFAULT not in _codes(named)
    assert _sanedil(left_out) == {}
    assert BY_DEFAULT not in _codes(left_out)


def _fund(**kwargs: object) -> ContractualFund:
    provenance = (
        bundled_repository().load_ccnl("edilizia-ance").parameters.health_funds[0]
    ).provenance
    values: dict[str, object] = {
        "code": "f",
        "description": "f",
        "employer": _amount(),
        "provenance": provenance,
    } | kwargs
    return ContractualFund(**values)  # type: ignore[arg-type]


def _amount() -> FundAmount:
    sanedil = bundled_repository().load_ccnl("edilizia-ance").parameters.health_funds
    employer = sanedil[0].employer
    assert employer is not None
    return employer


def test_a_fund_paid_by_default_is_no_choice() -> None:
    """A fund paid by default has no element nor group."""
    with pytest.raises(ValidationError, match="paid by default"):
        _fund(default_paid=True, group="g")
    with pytest.raises(ValidationError, match="paid by default"):
        _fund(default_paid=True, alternative=_amount())
    with pytest.raises(ValidationError, match="paid by default"):
        _fund(default_paid=True, alternative_in="other")


def test_the_funds_by_default() -> None:
    """Kept unless the employer states funds without them; noticed unstated."""
    default, owed = _fund(code="d", default_paid=True), _fund(code="o")
    funds = (default, owed)

    assert by_default(funds, None) == funds
    assert by_default(funds, frozenset()) == (owed,)
    assert by_default(funds, frozenset({"d"})) == funds
    assert default_notice(funds, frozenset({"d"})) == ()
    assert default_notice((owed,), None) == ()
    (notice,) = default_notice(funds, None)
    assert notice.message.startswith("the funds d are paid by default")
