"""The funds posted only when the employer names them, Commercio art. 259.

The contract prints no rate of the contributo di assistenza contrattuale:
the rates below are examples an employer could state.  Level 4 hired in 2025,
1257.46 + 524.22 = 1,781.68 a month: 1.20% is 21.38, 0.10% is 1.78, 0.40% is
7.13.  The worker's share comes off the net pay after the tax: 1,525.43 with
EBT and Fondo Est alone, 1,523.65 with it.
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
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.fund.health.default.policies import (
    ON_STATEMENT,
    by_default,
    statement_notice,
)
from italian_payroll_engine.fund.health.models import ContractualFund
from italian_payroll_engine.fund.health.stated.rules import (
    RATE_UNSTATED,
    with_stated_rates,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FundRate,
    FundRateBase,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 1)
_NATIONAL = "ascom_covelco"
_GROSS = FundRate(Decimal("0.012"), Decimal("0.001"), FundRateBase.MONTHLY_PAY)
_MINIMUM = FundRate(Decimal("0.012"), Decimal("0.001"), FundRateBase.MINIMUM)
_USUAL = frozenset({"ebt", "fondo_est"})


def _run(
    funds: frozenset[str] | None,
    rate: FundRate | None = None,
    province: str | None = "IT-MI",
    run: PayrollRun | None = None,
    elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, 3),
            payment_date=date(2026, 12, 18) if run else date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                individual_elements=elements,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                contractual_funds=funds,
                fund_rates={} if rate is None else {_NATIONAL: rate},
            ),
            facts=PeriodFacts(work_province=province),
        )
    )


def _shares(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith(_NATIONAL)
    }


def _fund(code: str) -> ContractualFund:
    funds = load_ccnl("commercio-confcommercio").parameters.health_funds
    return next(f for f in funds if f.code == code)


@pytest.mark.census("commercio-confcommercio")
def test_the_worker_share_is_off_the_net_pay() -> None:
    """1.20% and 0.10% of 1,781.68; the gross pay stays."""
    plain, named = _run(_USUAL), _run(_USUAL | {_NATIONAL}, _GROSS)

    assert _shares(named) == {"er": Decimal("21.38"), "emp": Decimal("1.78")}
    assert plain.period_net == Decimal("1525.43")
    assert named.period_net == Decimal("1523.65")
    assert named.period_gross == plain.period_gross
    assert RATE_UNSTATED not in {i.code for i in named.issues}


@pytest.mark.census("commercio-confcommercio")
def test_the_contribution_on_the_thirteenth() -> None:
    """The extra months are gross pay of the worker too."""
    result = _run(_USUAL | {_NATIONAL}, _GROSS, run=PayrollRun.thirteenth(2026, 12))

    assert _shares(result) == {
        "er": (result.period_gross * Decimal("0.012")).quantize(Decimal("0.01")),
        "emp": (result.period_gross * Decimal("0.001")).quantize(Decimal("0.01")),
    }


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("rate", "expected"),
    [
        (_GROSS, {"er": Decimal("23.78"), "emp": Decimal("1.98")}),
        (_MINIMUM, {"er": Decimal("21.38"), "emp": Decimal("1.78")}),
        (
            FundRate(Decimal("0.004"), Decimal(0), FundRateBase.MINIMUM),
            {"er": Decimal("7.13")},
        ),
    ],
    ids=["gross-pay", "minimum", "employer-alone"],
)
def test_the_stated_rate(rate: FundRate, expected: dict[str, Decimal]) -> None:
    """A superminimo of 200 is in the gross pay, 1,981.68, not in the minimum."""
    superminimo = IndividualElement(
        "superminimo", Decimal(200), absorbable=True, as_of=date(2026, 1, 1)
    )
    result = _run(_USUAL | {_NATIONAL}, rate, elements=(superminimo,))

    assert _shares(result) == expected


@pytest.mark.census("commercio-confcommercio")
def test_named_without_a_rate_it_is_a_notice() -> None:
    """Nothing is posted; the notice asks for the rate and does not block."""
    result = _run(_USUAL | {_NATIONAL})

    assert _shares(result) == {}
    (notice,) = [i for i in result.issues if i.code == RATE_UNSTATED]
    assert not notice.blocks
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.cause is IssueCause.FACT
    assert (notice.fact, notice.capability) == ("fund_rates", "contractual_funds")
    assert notice.message == (
        "the CCNL prints no rate of ascom_covelco, which the employer names: "
        "nothing is posted; state the rate and the base of the agreement it "
        "applies in EmployerProfile.fund_rates"
    )


def _employer(rates: dict[str, FundRate]) -> EmployerProfile:
    return EmployerProfile(headcount=Headcount(20), fund_rates=rates)


def test_two_funds_without_a_rate_are_named() -> None:
    """One notice for all; a fund with its own amount stays."""
    fund, usual = _fund(_NATIONAL), _fund("fondo_est")
    other = fund.model_copy(update={"code": "other"})

    ready, (notice,) = with_stated_rates((fund, usual, other), _employer({}))

    assert ready == (usual,)
    assert "no rate of ascom_covelco, other, which" in notice.message


def test_a_rate_of_a_fund_with_its_amount_is_rejected() -> None:
    """The CCNL prints the quota of Fondo Est."""
    with pytest.raises(InvalidInputError) as error:
        with_stated_rates((_fund("fondo_est"),), _employer({"fondo_est": _GROSS}))
    assert "the CCNL prints the amount of fondo_est: state no rate" in str(error.value)
    assert error.value.field == "EmployerProfile.fund_rates"
    assert error.value.feature == "employer"


def test_a_fund_without_a_measure_is_named_by_the_employer() -> None:
    """Without on_statement the engine would owe an amount nobody states."""
    data = _fund(_NATIONAL).model_dump() | {"on_statement": False}
    with pytest.raises(ValidationError, match="ascom_covelco: a fund without a meas"):
        ContractualFund.model_validate(data)


@pytest.mark.census("commercio-confcommercio")
def test_unnamed_it_is_a_notice() -> None:
    """No funds stated: nothing is withheld and a notice names the fund."""
    result = _run(None, _GROSS)

    assert _shares(result) == {}
    (notice,) = [i for i in result.issues if i.code == ON_STATEMENT]
    assert not notice.blocks
    assert notice.fact == "contractual_funds"
    assert notice.message == (
        "the CCNL provides for ascom_covelco and the measure or the payment "
        "depends on facts the run does not hold (a provincial agreement, the "
        "refusal of the worker): nothing is posted; name it in "
        "EmployerProfile.contractual_funds if the employer pays it, with its "
        "rate in EmployerProfile.fund_rates"
    )


def test_funds_stated_without_it_leave_no_notice() -> None:
    """An employer that states its funds does not pay the others."""
    result = _run(_USUAL)

    assert _shares(result) == {}
    assert ON_STATEMENT not in {i.code for i in result.issues}


def test_the_province_notice_leaves_it_out() -> None:
    """Without a work province only Sanimpresa may be owed unasked."""
    result = _run(_USUAL, province=None)
    messages = " ".join(i.message for i in result.issues)

    assert "sanimpresa are owed only in some provinces" in messages
    assert _NATIONAL not in messages


def test_the_selection_of_the_funds() -> None:
    """Kept only when named; the others follow their own rule."""
    named, usual = _fund(_NATIONAL), _fund("fondo_est")
    funds = (named, usual)

    assert by_default(funds, None) == (usual,)
    assert by_default(funds, frozenset()) == (usual,)
    assert by_default(funds, frozenset({_NATIONAL})) == funds
    assert statement_notice(funds, frozenset()) == ()
    assert statement_notice((usual,), None) == ()


def test_it_has_no_alternative() -> None:
    """A fund the employer must name owes no element in its place."""
    data = _fund(_NATIONAL).model_dump() | {"group": "assistance"}
    with pytest.raises(ValidationError, match="no alternative or group"):
        ContractualFund.model_validate(data)
