"""Run-scoped rotating weekly rest dates for holiday coincidence."""

from datetime import date
from typing import cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent


def _input(facts: PeriodFacts) -> PeriodInput:
    return PeriodInput(
        run=PayrollRun.regular(2026, 12),
        payment_date=date(2026, 12, 27),
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=facts,
    )


def test_rest_dates_are_normalized_and_mapped() -> None:
    """The stated 25 December date is the sole rest date, not every Friday."""
    day = date(2026, 12, 25)
    facts = PeriodFacts(weekly_rest_days=[day])  # type: ignore[arg-type]
    assert facts.weekly_rest_days == frozenset({day})
    assert _input(facts).calculation_request().weekly_rest_days == frozenset({day})
    empty = PeriodFacts(weekly_rest_days=cast("frozenset[date]", set()))
    assert _input(empty).facts.weekly_rest_days == frozenset()
    assert _input(PeriodFacts()).facts.weekly_rest_days is None


@pytest.mark.parametrize("value", [["2026-12-25"], "2026-12-25", [1]])
def test_non_dates_are_refused(value: object) -> None:
    """Only collections of real dates can declare a weekly rest."""
    with pytest.raises(InvalidInputError) as caught:
        PeriodFacts(weekly_rest_days=value)  # type: ignore[arg-type]
    assert caught.value.field == "PeriodFacts.weekly_rest_days"


def test_rest_date_outside_run_is_refused() -> None:
    """A November date cannot replace the rest weekday in December."""
    with pytest.raises(InvalidInputError) as caught:
        _input(PeriodFacts(weekly_rest_days=frozenset({date(2026, 11, 25)})))
    assert caught.value.field == "PeriodFacts.weekly_rest_days"
