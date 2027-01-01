"""Coverage checks use the same levels and dates as the planned run."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.rules import MonthChange, MonthSegment
from italian_payroll_engine.errors import MissingRuleError, UnknownLevelError
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.year.coverage import services
from italian_payroll_engine.year.payment.services import prepare_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
    year,
)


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


def test_coverage_checks_distinct_stretch_levels_in_first_use_order() -> None:
    """Hours-only stretches need no duplicate check of the same salary table."""
    request = period(commercio_l4(), 1).calculation_request()
    hours = WeeklyHours(Decimal(40))
    request = replace(
        request,
        month_segments=(
            MonthSegment(date(2026, 1, 1), "5", hours),
            MonthSegment(date(2026, 1, 8), "5", WeeklyHours(Decimal(30))),
            MonthSegment(date(2026, 1, 16), "4", hours),
        ),
        weekly_hours=hours,
    )
    assert services._levels(request, load_ccnl(request.ccnl_id), RunKind.REGULAR) == (
        "5",
        "4",
    )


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


def test_a_year_with_no_table_in_force_reports_its_first_run() -> None:
    """Level 4 tables moved to 2027: every 2026 run misses them, January first."""
    ccnl = load_ccnl("commercio-confcommercio")
    level = ccnl.level_by_code("4")
    last = level.base_salary.periods[-1]
    later = TimeSeries(
        periods=(last.model_copy(update={"valid_from": date(2027, 1, 1)}),)
    )
    levels = tuple(
        x.model_copy(update={"base_salary": later}) if x.code == "4" else x
        for x in ccnl.levels
    )
    payments = prepare_year(year(commercio_l4()), bundled_repository()).payments

    with pytest.raises(MissingRuleError) as raised:
        services.split_covered(ccnl.model_copy(update={"levels": levels}), payments)

    assert raised.value.as_of == date(2026, 1, 1)


def test_an_unknown_level_names_the_level_and_the_ccnl() -> None:
    """Commercio has no level ZZ."""
    ccnl = load_ccnl("commercio-confcommercio")

    with pytest.raises(UnknownLevelError) as raised:
        services._check_level(ccnl, "ZZ", False, (date(2026, 1, 1), None))

    assert raised.value.level_code == "ZZ"
    assert raised.value.ccnl_id == ccnl.meta.ccnl_id
