"""Competence-year payment ordering and withholding schedules."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence import services
from italian_payroll_engine.year.payment.services import tax_year_schedule
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

_MODULE = "italian_payroll_engine.year.competence.services."


def test_unidentified_opening_totals_report_opening_field() -> None:
    """An opening with unidentifiable earnings names the opening-state field."""
    state = fresh_tax_year(2026)
    earnings = replace(state.cash.earnings, gross=Decimal(100))
    state = replace(state, cash=replace(state.cash, earnings=earnings))
    with pytest.raises(InvalidInputError) as error:
        services.calculate_competence_year(
            year(commercio_l4(), opening_state=state),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
    assert error.value.field == "CompetenceYearPlan.opening_state"


def test_reversed_payment_order_reports_payment_dates_field() -> None:
    """A payment sequence reversing competence months names the dates field."""
    plan = year(commercio_l4(), payment_dates={"2026-01-regular": date(2026, 3, 1)})
    with pytest.raises(InvalidInputError) as error:
        services.calculate_competence_year(
            plan, repo=bundled_repository(), resolver=bundled_policies()
        )
    assert error.value.field == "CompetenceYearPlan.payment_dates"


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


def test_future_opening_rejects_unclosed_earlier_payments() -> None:
    """A later opening cannot omit payments in the earlier tax year."""
    plan = year(commercio_l4(), opening_state=fresh_tax_year(2027))
    with pytest.raises(InvalidInputError, match="not closed"):
        services.calculate_competence_year(
            plan, repo=bundled_repository(), resolver=bundled_policies()
        )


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
