"""Loyalty closing runs count whole months or years through the last day."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.loyalty.models import LoyaltyPremium
from italian_payroll_engine.compensation.loyalty.termination.services import (
    _anniversary,
    dismissal_award,
    early_award,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.errors import InvalidInputError
from tests.unit.italian_payroll_engine.compensation.loyalty.test_rules import _context

if TYPE_CHECKING:
    from types import SimpleNamespace

    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("edilizia-artigianato-cna")


def _dated_divisor(effective: date) -> TimeSeries:
    """Set the divisor before and after the given day.

    Returns:
        The 100-hour divisor until ``effective``, then 200 hours.
    """
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2025, 1, 1), valid_until=effective, value=Decimal(100)
            ),
            ValidityPeriod(valid_from=effective, valid_until=None, value=Decimal(200)),
        )
    )


@pytest.mark.parametrize(
    ("end", "expected"),
    [
        (date(2026, 1, 13), 0),
        (date(2026, 1, 14), 20),
        (date(2026, 1, 15), 10),
        (date(2025, 12, 15), 0),
    ],
)
def test_first_completed_twelfth_prices_the_hour_at_exit(
    end: date, expected: int
) -> None:
    """Dec 15 through Jan 14 is one month; 12 h x (2000/100) / 12 = 20.

    On Jan 15 the divisor changes to 200, so the same twelfth is EUR 10.
    """
    hire = date(2004 if end.month == 12 else 2005, 12, 15)
    ctx = cast("SimpleNamespace", _context(end.month, hire, year=end.year))
    clause = ctx.contract.ccnl.parameters.loyalty_premium
    clause.manual_hours = Decimal(12)
    clause.dismissal_pro_rata = True
    clause.hourly_divisor = None
    ctx.worker_category = WorkerCategory.OPERAIO
    ctx.contract.ccnl.parameters.hourly_divisor = _dated_divisor(date(2026, 1, 15))
    period = EmploymentPeriod(
        hire, end, ended_by=TerminationCause.DISMISSAL, disciplinary_dismissal=False
    )
    award = dismissal_award(cast("RunContext", ctx), clause, period)
    assert award.amount == expected
    if expected:
        (item,) = award.items
        (entry,) = award.entries
        (decision,) = award.decisions
        assert item.quantity == Decimal(1) / 12
        assert entry.policy_decision_id is not None
        assert award.taxed == (True, True, True)
        assert (decision.rule_version, decision.capability) == ("2026", "base_salary")
    else:
        assert award.items == ()


def test_leap_hire_anniversary_is_the_last_day_of_february() -> None:
    """The last day of the short February stands for the 29th."""
    assert _anniversary(date(2000, 2, 29), 2026) == date(2026, 2, 28)


@pytest.mark.parametrize(("day", "expected"), [(30, 0), (31, 80)])
def test_early_award_first_full_year_and_hourly_rate_day(
    day: int, expected: int
) -> None:
    """One calendar year ending Dec 31 earns 8 h at EUR 2000/200 = EUR 80."""
    hire = date(2025, 1, 1)
    end = date(2025, 12, day)
    ctx = cast("SimpleNamespace", _context(12, hire, year=2025))
    ctx.worker_category = WorkerCategory.OPERAIO
    ctx.contract.ccnl.parameters.hourly_divisor = _dated_divisor(date(2025, 12, 31))
    clause = LoyaltyPremium.model_validate({
        "service_years": 25,
        "recurrence": "once",
        "categories": ["operaio"],
        "manual_hours": 200,
        "early_hours": {"operaio": 8},
        "provenance": {"status": "missing"},
    })
    period = EmploymentPeriod(hire, end, ended_by=TerminationCause.DEATH)
    award = early_award(cast("RunContext", ctx), clause, period)
    assert award.amount == expected
    if expected:
        (item,) = award.items
        assert (item.quantity, item.kind) == (Decimal(1), "bonus_earning")
        assert award.taxed == (True, False, True)
    else:
        assert award.items == ()


def test_disciplinary_fact_is_only_valid_on_dismissal() -> None:
    """A resignation cannot supply a disciplinary dismissal indicator."""
    with pytest.raises(InvalidInputError, match="applies only to a dismissal"):
        EmploymentPeriod(
            started_on=date(2000, 4, 15),
            ended_on=date(2026, 10, 14),
            ended_by=TerminationCause.RESIGNATION,
            disciplinary_dismissal=False,
        )
