"""Payment dates of a competence-year plan."""

from __future__ import annotations

import copy
import pickle
from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.employment.inputs import Employment, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, ReinstatementBackpayEvent
from italian_payroll_engine.period.inputs import PeriodFacts
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan, _a_date
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)

_EMPLOYMENT = Employment(
    ccnl_id="commercio-confcommercio", level_code="4", contract_type=Permanent()
)
_EMPLOYER = EmployerProfile(headcount=Headcount(50))


def _plan(dates: object, payment_day: int = 28) -> CompetenceYearPlan:
    return CompetenceYearPlan(
        year=2026,
        employment=_EMPLOYMENT,
        employer=_EMPLOYER,
        payment_day=payment_day,
        payment_dates=dates,  # type: ignore[arg-type]
    )


def test_a_run_is_paid_on_its_date_or_on_the_payment_day() -> None:
    """December on 13 January 2027; the tredicesima on the 10th of December."""
    plan = _plan({12: date(2027, 1, 13)}, payment_day=10)

    assert str(plan.payment_for(PayrollRun.regular(2026, 12))) == (
        "2026-12-regular@2027-01-13"
    )
    assert str(plan.payment_for(PayrollRun.thirteenth(2026, 12))) == (
        "2026-12-thirteenth@2026-12-10"
    )
    assert plan.dated_runs == {"2026-12-regular"}


@pytest.mark.parametrize(
    ("dates", "field"),
    [
        ({12: "2027-01-13"}, "CompetenceYearPlan.payment_dates[12]"),
        ({12: datetime(2027, 1, 13)}, "CompetenceYearPlan.payment_dates[12]"),  # noqa: DTZ001
        ({13: date(2027, 1, 13)}, "CompetenceYearPlan.payment_dates[13]"),
        ({12: date(2026, 11, 30)}, "PaymentId.payment_date"),
        (
            {12: date(2027, 1, 13), "2026-12-regular": date(2027, 1, 14)},
            "CompetenceYearPlan.payment_dates['2026-12-regular']",
        ),
        ([date(2027, 1, 13)], "CompetenceYearPlan.payment_dates"),
    ],
    ids=["text", "datetime", "month 13", "before the month", "twice", "not a map"],
)
def test_rejects_payment_dates_that_cannot_pay_a_run(dates: object, field: str) -> None:
    """A date per run of the year, not before the run month."""
    with pytest.raises(InvalidInputError) as info:
        _plan(dates)

    assert info.value.field == field


def test_the_plan_keeps_its_own_copy_of_the_dates() -> None:
    """A caller editing its dict after the plan is built changes nothing."""
    dates = {12: date(2026, 12, 18)}
    plan = _plan(dates)
    dates[12] = date(2026, 12, 20)

    assert plan.payment_dates == {12: date(2026, 12, 18)}


def test_the_dates_of_a_plan_cannot_be_changed() -> None:
    """The exposed dates are the ones the plan pays on, and stay so."""
    plan = _plan({12: date(2026, 12, 18)})

    with pytest.raises(TypeError):
        plan.payment_dates[12] = date(2027, 1, 13)  # type: ignore[index]

    assert plan.payment_dates == {12: date(2026, 12, 18)}
    assert str(plan.payment_for(PayrollRun.regular(2026, 12))) == (
        "2026-12-regular@2026-12-18"
    )


def test_the_facts_of_a_plan_cannot_be_changed() -> None:
    """A month's facts read by the runs are the ones the plan exposes."""
    facts = PeriodFacts(regione="IT-25")
    plan = CompetenceYearPlan(
        year=2026, employment=_EMPLOYMENT, employer=_EMPLOYER, periods={3: facts}
    )

    with pytest.raises(TypeError):
        plan.periods[4] = facts  # type: ignore[index]

    assert plan.periods == {3: facts}
    assert plan.facts_for(PayrollRun.regular(2026, 3)) is facts
    assert plan.facts_for(PayrollRun.regular(2026, 4)) is plan.default_facts
    assert dict(plan.facts_by_run) == {"2026-03-regular": facts}
    event = AbsenceEvent(date(2026, 3, 9), Decimal(8), hourly_rate=Decimal(10))
    updated = plan.with_events(3, event)
    assert updated.facts_for(PayrollRun.regular(2026, 3)) == replace(
        facts, events=(event,)
    )
    assert plan.facts_for(PayrollRun.regular(2026, 3)) is facts


def test_a_copied_plan_keeps_its_runs() -> None:
    """A deep copy and a pickle round trip pay and read the same runs."""
    plan = _plan({12: date(2027, 1, 13)})

    for twin in (copy.deepcopy(plan), pickle.loads(pickle.dumps(plan))):
        assert twin == plan
        assert twin.payment_for(PayrollRun.regular(2026, 12)) == plan.payment_for(
            PayrollRun.regular(2026, 12)
        )


def test_reinstatement_cannot_be_paid_twice_across_runs() -> None:
    """Two different run facts must not book the same restored days twice."""
    first = ReinstatementBackpayEvent(
        date(2026, 3, 10), date(2026, 1, 1), date(2026, 2, 28)
    )
    second = ReinstatementBackpayEvent(
        date(2026, 4, 10), date(2026, 2, 28), date(2026, 3, 31)
    )
    with pytest.raises(InvalidInputError, match="overlaps") as error:
        CompetenceYearPlan(
            year=2026,
            employment=_EMPLOYMENT,
            employer=_EMPLOYER,
            periods={3: PeriodFacts(events=(first,)), 4: PeriodFacts(events=(second,))},
        )
    assert error.value.field == "CompetenceYearPlan.periods"
    assert error.value.feature == "competence_year_plan"


@pytest.mark.parametrize("year_value", [1969, 9999])
def test_year_outside_supported_range_is_rejected(year_value: int) -> None:
    """The supported years run from 1970 through 9998.

    A plan of 9999 could pay its December in 10000, which is not a date.
    """
    with pytest.raises(InvalidInputError) as error:
        CompetenceYearPlan(year=year_value, employment=_EMPLOYMENT, employer=_EMPLOYER)
    assert error.value.field == "CompetenceYearPlan.year"
    assert error.value.feature == "competence_year_plan"


def test_first_supported_year_is_accepted() -> None:
    """1970 is the inclusive lower year boundary."""
    assert (
        CompetenceYearPlan(year=1970, employment=_EMPLOYMENT, employer=_EMPLOYER).year
        == 1970
    )


def test_non_date_rejection_identifies_field_and_feature() -> None:
    """A number is not a payment date and retains its validation context."""
    with pytest.raises(InvalidInputError) as error:
        _a_date(123, "payment_dates[1]")
    assert error.value.field == "payment_dates[1]"
    assert error.value.feature == "competence_year_plan"
    assert str(error.value) == (
        "payment_dates[1] must be a date (not a datetime); got 123"
    )


def test_events_in_default_facts_identify_field_and_feature() -> None:
    """Events cannot apply to all runs through the default facts."""
    event = AbsenceEvent(date(2026, 2, 9), Decimal(8), hourly_rate=Decimal(10))
    facts = replace(RESIDENT_ALGHERO, events=(event,))
    with pytest.raises(InvalidInputError) as error:
        year(commercio_l4(), facts=facts)
    assert error.value.field == "CompetenceYearPlan.default_facts"
    assert error.value.feature == "competence_year_plan"


def test_events_in_default_facts_explain_where_to_put_them() -> None:
    """The rejection explains why events belong in individual periods."""
    event = AbsenceEvent(date(2026, 2, 9), Decimal(8), hourly_rate=Decimal(10))
    facts = replace(RESIDENT_ALGHERO, events=(event,))
    with pytest.raises(InvalidInputError) as error:
        year(commercio_l4(), facts=facts)
    assert str(error.value) == (
        "default_facts must carry no event: it applies to every run "
        "without an entry in periods; put events in periods"
    )


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("employment", None),
        ("employer", None),
        ("prior_year", None),
        ("default_facts", None),
        ("current_year", 1),
        ("calendar_override", 1),
        ("opening_state", 1),
        ("payment_day", 0),
        ("payment_day", 29),
        ("periods", {1: None}),
        ("periods", {13: PeriodFacts()}),
        ("employment_changes", [EmploymentChange(date(2025, 1, 1), level_code="3")]),
    ],
)
def test_invalid_plan_fields_identify_context(name: str, value: object) -> None:
    """Invalid values identify the field and the plan feature."""
    kwargs: dict[str, object] = {
        "year": 2026,
        "employment": _EMPLOYMENT,
        "employer": _EMPLOYER,
    }
    kwargs[name] = value
    with pytest.raises(InvalidInputError) as error:
        CompetenceYearPlan(**kwargs)  # type: ignore[arg-type]
    assert error.value.field is not None
    assert error.value.field.startswith(f"CompetenceYearPlan.{name}")
    expected_feature = (
        "employment_change" if name == "employment_changes" else "competence_year_plan"
    )
    assert error.value.feature == expected_feature


def test_payment_day_one_is_accepted() -> None:
    """The first day is included in the documented range 1-28."""
    assert _plan({}, payment_day=1).payment_for(
        PayrollRun.regular(2026, 3)
    ).payment_date == date(2026, 3, 1)


def test_employment_changes_are_copied_to_a_tuple() -> None:
    """A caller's mutable list cannot change the plan's changes."""
    changes = [EmploymentChange(date(2026, 3, 1), level_code="3")]
    plan = CompetenceYearPlan(
        year=2026,
        employment=_EMPLOYMENT,
        employer=_EMPLOYER,
        employment_changes=changes,  # type: ignore[arg-type]
    )
    changes.clear()
    assert plan.employment_changes == (
        EmploymentChange(date(2026, 3, 1), level_code="3"),
    )


@pytest.mark.parametrize(
    ("start", "service", "accepted"),
    [
        (date(2026, 3, 1), date(2026, 3, 1), True),
        (date(2026, 3, 1), date(2026, 4, 1), False),
        (date(2025, 1, 1), date(2026, 2, 1), False),
        (date(2027, 1, 1), date(2027, 1, 1), True),
    ],
)
def test_seniority_is_validated_at_first_employment_month(
    start: date, service: date, accepted: bool
) -> None:
    """The first run is January for existing employment, otherwise the hire month."""
    employment = replace(
        _EMPLOYMENT,
        employment_period=EmploymentPeriod(start),
        seniority=SeniorityFact.since(service, SenioritySource.EMPLOYER_RECORDS),
    )
    if accepted:
        assert (
            CompetenceYearPlan(
                year=2026, employment=employment, employer=_EMPLOYER
            ).employment
            == employment
        )
    else:
        with pytest.raises(InvalidInputError):
            CompetenceYearPlan(year=2026, employment=employment, employer=_EMPLOYER)


def test_with_events_rejects_a_run_from_another_year() -> None:
    """The invalid run is identified as the with_events argument."""
    with pytest.raises(InvalidInputError) as error:
        _plan({}).with_events("2025-03-regular")
    assert error.value.field == "CompetenceYearPlan.with_events"


def test_apprentice_months_start_at_hire_in_the_plan_year() -> None:
    """A March hire has completed one month by April."""
    employment = replace(
        _EMPLOYMENT,
        contract_type=Apprentice(months_elapsed=0),
        employment_period=EmploymentPeriod(date(2026, 3, 1)),
    )
    plan = CompetenceYearPlan(year=2026, employment=employment, employer=_EMPLOYER)
    result = plan.employment_for(PayrollRun.regular(2026, 4), date(2026, 4, 28))
    assert isinstance(result.contract_type, Apprentice)
    assert result.contract_type.months_elapsed == 1
