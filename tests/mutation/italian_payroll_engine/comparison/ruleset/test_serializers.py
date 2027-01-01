"""Tests for the text form of a rules diff."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from italian_payroll_engine.comparison.ruleset.serializers import format_diff
from italian_payroll_engine.comparison.ruleset.services import (
    RegressionStatus,
    RuleChange,
    RulesDiff,
)
from italian_payroll_engine.provenance.ruleset.models import RulesetReadiness


def _change(
    label: str, unit: str, before: str | None, after: str | None, on: date
) -> RuleChange:
    return RuleChange(
        path="rule",
        label=label,
        unit=unit,
        from_value=None if before is None else Decimal(before),
        to_value=None if after is None else Decimal(after),
        effective_date=on,
        provenance=None,
    )


def _diff(
    changes: tuple[RuleChange, ...] = (),
    scenarios: int = 0,
    status: RegressionStatus = "not_run",
) -> RulesDiff:
    return RulesDiff(
        ccnl_id="test",
        from_date=date(2026, 1, 1),
        to_date=date(2026, 12, 1),
        changes=changes,
        affected_rules=len(changes),
        affected_scenarios=scenarios,
        regression_status=status,
        readiness=RulesetReadiness.AI_VERIFIED,
        generated_at=datetime(2026, 9, 1, tzinfo=UTC),
    )


def test_each_change_is_written_by_unit_with_the_sorted_effective_dates() -> None:
    """Amounts show in euro, percentages with four places, other units named."""
    changes = (
        _change("Pay", "EUR/month", "1850", "1920", date(2026, 11, 1)),
        _change("Annual", "EUR/year", None, "12000", date(2026, 6, 1)),
        _change("Rate", "%", "1.5", None, date(2026, 11, 1)),
        _change("Hours", "hours", "40", "38", date(2026, 6, 1)),
    )

    assert format_diff(_diff(changes)).split("\n") == [
        "Changed:",
        "  Pay",
        "  €1,850.00 -> €1,920.00",
        "  Annual",
        "  (new) -> €12,000.00",
        "  Rate",
        "  1.5000 -> (removed)",
        "  Hours",
        "  40 hours -> 38 hours",
        "",
        "Effective:",
        "  2026-06-01",
        "  2026-11-01",
        "",
        "Affected rules:",
        "  4",
        "",
        "Readiness:",
        "  ai_verified",
    ]


@pytest.mark.parametrize(
    ("scenarios", "status"), [(1, "not_run"), (0, "passed"), (3, "failed")]
)
def test_scenarios_are_shown_when_some_are_affected_or_tests_ran(
    scenarios: int, status: RegressionStatus
) -> None:
    """One affected scenario, or a regression run, is enough for the block."""
    assert format_diff(_diff(scenarios=scenarios, status=status)).split("\n") == [
        "Changed:",
        "  (no changes detected)",
        "",
        "Affected rules:",
        "  0",
        "",
        "Affected scenarios:",
        f"  {scenarios}",
        "",
        "Regression tests:",
        f"  {status}",
        "",
        "Readiness:",
        "  ai_verified",
    ]


def test_scenarios_are_left_out_when_none_is_affected_and_no_test_ran() -> None:
    """A diff without scenario impact has no scenario block."""
    assert format_diff(_diff()).split("\n") == [
        "Changed:",
        "  (no changes detected)",
        "",
        "Affected rules:",
        "  0",
        "",
        "Readiness:",
        "  ai_verified",
    ]
