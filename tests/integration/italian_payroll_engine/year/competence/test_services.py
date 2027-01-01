"""Competence-year payment ordering and withholding schedules."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from unittest.mock import patch

from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence import services
from italian_payroll_engine.year.payment.services import tax_year_schedule
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

_MODULE = "italian_payroll_engine.year.competence.services."


def test_year_returns_computed_runs() -> None:
    """The result contains the runs that were calculated, in payment order."""
    result = services.calculate_competence_year(
        year(commercio_l4()),
        repo=bundled_repository(),
        resolver=bundled_policies(),
        limit=1,
    )
    assert len(result.period_results) == 1
    assert result.period_results[0].period_id.month == 1


def test_own_tax_year_has_no_projected_payments() -> None:
    """The competence year schedule contains only its actual payments."""
    with patch(_MODULE + "_projection", wraps=services._projection) as projection:
        services.calculate_competence_year(
            year(commercio_l4()),
            repo=bundled_repository(),
            resolver=bundled_policies(),
            limit=1,
        )
    projection.assert_not_called()


def test_late_payment_schedule_projects_next_year_runs() -> None:
    """A late December payment is followed by the next year's standard runs."""
    plan = year(
        commercio_l4(),
        payment_dates={
            "2026-12-regular": date(2027, 1, 20),
            "2026-12-thirteenth": date(2027, 1, 20),
        },
    )
    with patch(_MODULE + "tax_year_schedule", wraps=tax_year_schedule) as schedule:
        services.calculate_competence_year(
            plan, repo=bundled_repository(), resolver=bundled_policies()
        )
    late = schedule.call_args_list[-1].args
    assert late[0] == 2027
    assert len(late[2]) == 2
    assert len(late[3]) == 14
    assert all(slot.payment.tax_year == 2027 for slot in late[3])


def test_limit_stops_before_opening_next_tax_year() -> None:
    """A limit reached in the first year does not open the next one."""
    plan = year(
        commercio_l4(),
        payment_dates={
            "2026-12-regular": date(2027, 1, 20),
            "2026-12-thirteenth": date(2027, 1, 20),
        },
    )
    with patch(_MODULE + "_open_tax_year", wraps=services._open_tax_year) as opening:
        result = services.calculate_competence_year(
            plan, repo=bundled_repository(), resolver=bundled_policies(), limit=12
        )
    assert len(result.period_results) == 12
    assert [call.args[1] for call in opening.call_args_list] == [2026]


def test_limit_counts_runs_in_both_tax_years() -> None:
    """Twelve earlier payments leave room for only one late payment."""
    plan = year(
        commercio_l4(),
        payment_dates={
            "2026-12-regular": date(2027, 1, 20),
            "2026-12-thirteenth": date(2027, 1, 20),
        },
    )
    result = services.calculate_competence_year(
        plan, repo=bundled_repository(), resolver=bundled_policies(), limit=13
    )
    assert len(result.period_results) == 13
    assert result.period_results[-1].payment_date == date(2027, 1, 20)


def test_completed_year_is_not_recomputed_from_next_year_opening() -> None:
    """A later opening carrying all closed runs needs no repeated payments."""
    plan = year(commercio_l4())
    completed = services.calculate_competence_year(
        plan,
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    result = services.calculate_competence_year(
        replace(plan, opening_state=completed.next_opening_state),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert result.period_results == ()
    assert result.opening_state == completed.next_opening_state


def test_result_and_run_record_bundle_version() -> None:
    """The requested knowledge version is retained by the year and run."""
    result = services.calculate_competence_year(
        year(commercio_l4()),
        repo=bundled_repository(),
        resolver=bundled_policies(),
        bundle_version="test-version",
        limit=1,
    )
    assert result.bundle_version == "test-version"
    assert result.period_results[0].bundle_version == "test-version"


def test_result_and_run_record_operational_mode() -> None:
    """The operational payability policy applies to the year and its run."""
    result = services.calculate_competence_year(
        year(commercio_l4()),
        repo=bundled_repository(),
        resolver=bundled_policies(),
        mode=EngineMode.OPERATIONAL,
        limit=1,
    )
    assert result.mode is EngineMode.OPERATIONAL
    assert result.period_results[0].mode is EngineMode.OPERATIONAL
