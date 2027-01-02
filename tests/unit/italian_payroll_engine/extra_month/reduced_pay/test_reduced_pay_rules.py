"""Guard the bounds, sign and scale of day-weighted ratei."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.accrual_comparison.models import (
    AccrualComparison,
)
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.reduced_pay.rules import with_reduced_pay
from italian_payroll_engine.extra_month.reduced_pay.services import reduced_shares
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.inputs import EmploymentPeriod


def _month() -> ExtraMonthAccrual:
    return ExtraMonthAccrual.of(
        ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "thirteenth", 12),
        2026,
        EmploymentPeriod(date(2026, 6, 1), date(2026, 6, 30)),
    )


@pytest.mark.parametrize(
    ("days", "share", "expected"),
    [(30, "0.5", "0.5"), (15, "0.5", "0.75"), (30, "0", "0"), (15, "1", "1")],
)
def test_share_sign_and_factor(days: int, share: str, expected: str) -> None:
    """One EUR 100 rateo: half a month at half pay costs EUR 25."""
    reduced = {date(2026, 6, i): Decimal(share) for i in range(1, days + 1)}
    result = with_reduced_pay(_month(), reduced)
    assert (result.fraction * Decimal(1200)).quantize(Decimal("0.01")) == Decimal(
        expected
    ) * 100


def test_outside_window_and_non_accruing_days_do_not_reduce() -> None:
    """Unpaid days already deducted cannot be deducted twice."""
    event = {date(2025, 6, 1): Decimal(0), date(2026, 6, 1): Decimal(0)}
    result = with_reduced_pay(_month(), event, frozenset({date(2026, 6, 1)}))
    assert result.fraction == Decimal(1) / 12


def test_reduced_day_in_nonqualifying_month_does_not_remove_next_rateo() -> None:
    """A 14-day June does not earn a rateo; July earns EUR 100 intact."""
    accrual = ExtraMonthAccrual.of(
        ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "thirteenth", 12),
        2026,
        EmploymentPeriod(date(2026, 6, 17), date(2026, 7, 31)),
    )
    result = with_reduced_pay(accrual, {date(2026, 6, 17): Decimal("0.5")})
    assert (result.fraction * Decimal(1200)).quantize(Decimal("0.01")) == Decimal(100)


@pytest.mark.parametrize(
    ("comparison", "reduced", "left"),
    [
        (AccrualComparison.SERVICE_DAYS_365, 30, "15"),
        (AccrualComparison.SERVICE_DAYS_365, 2, "29"),
        (AccrualComparison.DAYS_365, 2, "29"),
    ],
)
def test_a_reduced_day_takes_its_share_of_a_rateo_by_days(
    comparison: AccrualComparison, reduced: int, left: str
) -> None:
    """Thirty days in May accrue 30/365: each at half pay leaves half a day.

    May has 31 days and no whole rateo, so each day counts one 365th.
    """
    accrual = ExtraMonthAccrual.of(
        ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "thirteenth", 12),
        2026,
        EmploymentPeriod(date(2026, 5, 2), date(2026, 5, 31)),
        rule=MonthAccrualRule(comparison=comparison),
    )
    shares = {date(2026, 5, 1 + i): Decimal("0.5") for i in range(1, reduced + 1)}
    fraction = with_reduced_pay(accrual, shares).fraction
    assert round(fraction * 365, 10) == Decimal(left)


def test_explicitly_disabled_clause_changes_nothing() -> None:
    """The provenance of a disabled optional field cannot reduce a rateo."""
    ccnl = load_ccnl("istruzione-ricerca-aran")
    rule = ccnl.parameters.thirteenth_reduced_pay
    assert rule is not None
    disabled = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={
                    "thirteenth_reduced_pay": rule.model_copy(update={"enabled": False})
                }
            )
        }
    )
    event = AbsenceEvent(
        date(2026, 6, 1),
        hours=Decimal(8),
        reason="criminal_case_suspension",
        suspends_accrual=False,
    )
    assert reduced_shares(disabled, (event,), "ASSISTENTE") == {}


def test_prior_loss_is_bounded_by_earned_ratei() -> None:
    """A half-rateo fact loses EUR 50; too much cannot pay negative EUR."""
    assert (
        with_reduced_pay(_month(), {}, prior_lost_ratei=Decimal("0.5")).fraction * 1200
    ).quantize(Decimal("0.01")) == Decimal(50)
    assert with_reduced_pay(_month(), {}, prior_lost_ratei=Decimal(2)).fraction == 0
