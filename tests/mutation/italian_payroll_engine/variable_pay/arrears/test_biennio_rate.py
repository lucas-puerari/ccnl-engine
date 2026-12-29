"""The rate of the separate taxation of arrears from the income of the biennio.

Art. 21 TUIR (Normattiva, text in force from 31-12-2024 to 31-12-2026,
page sha256 9638f2c5aec6e3615193a672b6d07c3cd31083640b1c890b73022aa9951745f1):
c. 1, "l'aliquota corrispondente alla metà del reddito complessivo netto del
contribuente nel biennio anteriore all'anno in cui [...] sono percepiti"
for the arrears of art. 17 c. 1 lett. b; c. 3, a year without income takes
half the other's, two years without income the rate of the first bracket.

Arrears of June 2025 paid in March 2026, EUR 2,000.00.  Income 30,000 and
32,000: half 31,000, IRPEF 2026 28,000 x 23% + 3,000 x 33% = 7,430, rate
7,430 / 31,000; the taxable is 2,000 less 189.80 of employee INPS (9.49%),
tax 1,810.20 x rate = 433.86.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
    DecisionOrigin,
    IssueCause,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import PeriodState, PriorYearTaxFacts
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.handlers import (
    UNUSED_DEDUCTIONS_UNKNOWN,
)
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ARREARS = ArrearsEvent(
    date(2026, 3, 28), Decimal("2000.00"), reference_period=PeriodId(2025, 6)
)


def _run(
    biennio: tuple[Decimal, Decimal] | None, event: ArrearsEvent = _ARREARS
) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            opening_state=PeriodState.zero(),
            events=(event,),
            prior_year=PriorYearTaxFacts(net_income_biennio=biennio),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _separate(result: PeriodResult) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.SEPARATE_TAX
        ),
        Decimal(0),
    )


def _decision(result: PeriodResult) -> CalculationDecision:
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "contract_renewal_arrears"
        and d.origin is DecisionOrigin.ENGINE
    )
    return decision


@pytest.mark.parametrize(
    ("biennio", "rate"),
    [
        ((Decimal(30_000), Decimal(32_000)), Decimal(7430) / Decimal(31_000)),
        ((Decimal(0), Decimal(20_000)), Decimal("0.23")),
        ((Decimal(0), Decimal(0)), Decimal("0.23")),
    ],
)
def test_the_engine_rates_the_arrears_on_half_the_biennio(
    biennio: tuple[Decimal, Decimal], rate: Decimal
) -> None:
    """Half the income of the two years at the 2026 brackets."""
    result = _run(biennio)
    decision = _decision(result)
    tax = (Decimal("1810.20") * rate).quantize(Decimal("0.01"), ROUND_HALF_UP)

    assert _separate(result) == tax
    assert decision.status is CalculationStatus.PROVISIONAL
    assert (decision.inputs["separate_tax_rate"], decision.inputs["rate_source"]) == (
        rate,
        "biennio",
    )
    (issue,) = (i for i in result.issues if i.code == UNUSED_DEDUCTIONS_UNKNOWN)
    assert (issue.fact, issue.cause, issue.status) == (
        "unused_deductions",
        IssueCause.FACT,
        CalculationStatus.INCOMPLETE,
    )
    assert issue.capability == "contract_renewal_arrears"
    assert "arrears_unused_deductions" not in {lim.id for lim in result.limitations}


def test_thirty_and_thirty_two_thousand_tax_433_86() -> None:
    """The hand figure of the module docstring."""
    assert _separate(_run((Decimal(30_000), Decimal(32_000)))) == Decimal("433.86")


def test_a_caller_rate_prevails() -> None:
    """The caller's 23% whatever the biennio; the deductions are still a fact."""
    stated = replace(_ARREARS, separate_tax_rate=Decimal("0.23"))
    result = _run((Decimal(30_000), Decimal(32_000)), stated)

    assert _separate(result) == Decimal("416.35")
    assert _decision(result).inputs["rate_source"] == "caller"
    assert UNUSED_DEDUCTIONS_UNKNOWN in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("unused", "tax"),
    [
        (Decimal(0), Decimal("433.86")),
        (Decimal("100.00"), Decimal("333.86")),
        (Decimal("600.00"), Decimal(0)),
    ],
)
def test_the_unused_deductions_reduce_the_separate_tax(
    unused: Decimal, tax: Decimal
) -> None:
    """Art. 21 c. 4 TUIR: the unused deductions reduce the tax, never below zero.

    "ridotta di un importo pari a quello delle detrazioni [...] se e nella
    misura in cui non siano state fruite".
    """
    stated = replace(_ARREARS, unused_deductions=unused)
    result = _run((Decimal(30_000), Decimal(32_000)), stated)

    assert _separate(result) == tax
    assert _decision(result).inputs["unused_deductions"] == unused
    assert _decision(result).status is CalculationStatus.FINAL
    assert UNUSED_DEDUCTIONS_UNKNOWN not in {i.code for i in result.issues}


def test_negative_unused_deductions_are_rejected() -> None:
    """An amount of deductions is not negative."""
    with pytest.raises(InvalidInputError, match="unused_deductions"):
        replace(_ARREARS, unused_deductions=Decimal(-1))


def test_without_rate_or_biennio_the_separate_tax_is_open() -> None:
    """No separate tax, an incomplete decision and the fact to state."""
    result = _run(None)
    decision = _decision(result)

    assert _separate(result) == Decimal(0)
    assert (decision.status, decision.amount) == (CalculationStatus.INCOMPLETE, None)
    assert "net_income_biennio" in {i.fact for i in result.issues}


@pytest.mark.parametrize("biennio", [(Decimal(1),), (Decimal(-1), Decimal(1))])
def test_the_biennio_is_two_non_negative_amounts(
    biennio: tuple[Decimal, ...],
) -> None:
    """One amount, or a negative one, is rejected."""
    with pytest.raises(InvalidInputError, match="net_income_biennio"):
        PriorYearTaxFacts(net_income_biennio=biennio)  # type: ignore[arg-type]
