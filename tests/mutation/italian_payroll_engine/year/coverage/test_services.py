"""Coverage checks use the same levels and dates as the planned run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock, patch

from italian_payroll_engine.compensation.change.rules import MonthChange
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.year.coverage import services


def test_level_checks_seniority_on_the_reading_day() -> None:
    """A stated seniority reads that level's series on the salary reading day."""
    ccnl = MagicMock()
    level = ccnl.level_by_code.return_value
    seniority = MagicMock()
    ccnl.parameters.seniority_increments.amount_by_level = {"L4": seniority}
    first = date(2026, 2, 1)
    hire = date(2026, 2, 25)
    period = MagicMock()
    period.started_on = hire
    level.base_salary.period_at.side_effect = lambda day: None if day == first else True

    services._check_level(ccnl, "L4", True, (first, period))

    level.base_salary.value_at.assert_called_once_with(hire)
    seniority.value_at.assert_called_once_with(hire)


def test_level_does_not_read_seniority_when_not_stated() -> None:
    """A series present for the level is irrelevant without stated seniority."""
    ccnl = MagicMock()
    seniority = MagicMock()
    ccnl.parameters.seniority_increments.amount_by_level = {"L4": seniority}

    services._check_level(ccnl, "L4", False, (date(2026, 1, 1), None))

    seniority.value_at.assert_not_called()


def test_levels_include_both_sides_of_promotion() -> None:
    """A mid-month promotion prices both the old and the new level."""
    request = MagicMock()
    request.month_segments = ()
    request.level_code = "L3"
    ccnl = MagicMock()
    change = MonthChange("L4", Decimal("0.5"), date(2026, 1, 16))
    with patch.object(services, "month_change", return_value=change) as month_change:
        levels = services._levels(request, ccnl, RunKind.REGULAR)

    assert levels == ("L4", "L3")
    month_change.assert_called_once_with(request, ccnl, RunKind.REGULAR)


def test_split_checks_seniority_and_run_kind() -> None:
    """Coverage passes the contract, run kind and stated seniority to its checks."""
    ccnl = MagicMock()
    planned = MagicMock()
    planned.payment.run_id.kind = RunKind.REGULAR
    planned.payment.competence = date(2026, 1, 1)
    request = MagicMock()
    request.seniority = object()
    with (
        patch.object(services, "run_request", return_value=request),
        patch.object(services, "_levels", return_value=("L4",)) as levels,
        patch.object(services, "_check_level") as check,
    ):
        covered, uncovered = services.split_covered(ccnl, (planned,))

    assert covered == (planned,)
    assert uncovered == ()
    levels.assert_called_once_with(request, ccnl, RunKind.REGULAR)
    check.assert_called_once_with(
        ccnl, "L4", True, (date(2026, 1, 1), request.employment_period)
    )
