"""The days of CISOA on the payslip of a farm worker of Area 2.

March 2026: 1,364.33 a month with the increments, 52.47 a day and 5.25 of
top-up.  July: 1,432.17, 55.08 a day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.weather.farm.handlers import (
    DAYS_UNKNOWN,
    REQUIREMENT,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import WeatherStopDay, WeatherStopEvent
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    PART_TIME,
    agri_run,
    otd_run,
    posted,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )

D = Decimal
_FIELD = "WeatherStopEvent.days"


def _stop(
    month: int, day: int, hours: str = "6.5", *, other: bool = False, used: int | None
) -> WeatherStopEvent:
    stop = WeatherStopDay(date(2026, month, day), D(hours))
    return WeatherStopEvent((stop,), days_in_year=used, other_cause=other)


def _decision(result: PeriodResult) -> CalculationDecision:
    (found,) = [d for d in result.decisions if d.capability == "weather_stop"]
    return found


def _issues(result: PeriodResult) -> dict[str, CalculationIssue]:
    return {i.code: i for i in result.issues if i.capability == "weather_stop"}


def test_a_day_the_employer_advances() -> None:
    """52.47 off, 46.12 of INPS and 5.25 of the employer: 51.37 in all."""
    result = agri_run(_stop(3, 10, used=0))
    items = {
        i.kind: (i.amount, i.quantity) for i in result.pay_items if "evt0" in i.item_id
    }
    assert items == {
        "absence_deduction": (D("52.47"), D(1)),
        "maternity_item": (D("46.12"), D(1)),
        "absence_integration_item": (D("5.25"), D(1)),
    }
    decision = _decision(result)
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "ccnl_treatment_applied"
    assert decision.rule.endswith("work_rules.insured_absence.farm_stop")
    assert decision.source is not None
    assert decision.amount == D("51.37")
    assert decision.inputs == {
        "days": D(1),
        "deduction": D("52.47"),
        "advance": D("46.12"),
        "contractual_wage": D("52.47"),
        "top_up": D("5.25"),
    }
    (issue,) = _issues(result).values()
    assert (issue.code, issue.blocks) == (REQUIREMENT, False)
    assert issue.cause is IssueCause.CONDITION
    assert "six months" not in issue.message


def test_a_day_inps_pays() -> None:
    """July 2026: 55.08 off and 5.51, no advance and nothing to say."""
    result = agri_run(_stop(7, 20, used=None), month=7)
    decision = _decision(result)
    assert decision.reason_code == "paid_by_inps"
    assert (decision.amount, decision.inputs["advance"]) == (D("5.51"), D(0))
    assert posted(result)["evt0_days"] == D("55.08")
    assert _issues(result) == {}


def test_the_ninetieth_day_is_paid_and_the_next_is_not() -> None:
    """L. 457/1972 art. 8: 'per la durata massima di novanta giorni nell'anno'."""
    assert _decision(agri_run(_stop(3, 10, used=89))).amount == D("51.37")
    with pytest.raises(InvalidInputError, match="90 days a year and 90 are") as error:
        agri_run(_stop(3, 10, used=90))
    assert (error.value.field, error.value.feature) == (_FIELD, "weather_stop")


@pytest.mark.parametrize(("day", "asked"), [(15, False), (16, True)])
def test_the_days_are_asked_when_ninety_can_be_passed(day: int, *, asked: bool) -> None:
    """89 days but Sundays go from 1 January to 14 April 2026, 90 to the 15th."""
    issue = _issues(agri_run(_stop(4, day, used=None), month=4)).get(DAYS_UNKNOWN)
    assert (issue is not None) is asked
    if issue is not None:
        assert (issue.fact, issue.blocks) == ("days_in_year", True)
        assert issue.status is CalculationStatus.INCOMPLETE


@pytest.mark.parametrize(
    ("month", "hours", "other", "reason"),
    [
        (3, "6.49", False, "a whole day of 6.50"),
        (7, "3.24", False, "half a day of 6.50"),
        (7, "4", True, "a whole day of 6.50"),
    ],
    ids=["march", "july", "july-other-cause"],
)
def test_a_day_too_short(month: int, hours: str, reason: str, *, other: bool) -> None:
    """Half a day is enough only for the weather from July to December 2026."""
    with pytest.raises(InvalidInputError, match=reason) as error:
        agri_run(_stop(month, 20, hours, other=other, used=0), month=month)
    assert (error.value.field, error.value.feature) == (_FIELD, "weather_stop")


def test_half_a_day_of_a_part_timer() -> None:
    """24 hours of 39: two hours are half of its day, half of 24/39 of a 26th."""
    result = agri_run(_stop(7, 20, "2", used=None), month=7, **PART_TIME)
    assert _decision(result).inputs["days"] == D("0.5")
    assert posted(result)["evt0_top_up"] == D("1.69")


def test_the_tfr_of_who_is_paid_by_the_hour() -> None:
    """53.77 a day more; the base of the others is whole, the 0.50% on the INPS base."""
    event = _stop(7, 20, used=None)
    month = [posted(agri_run(*e, month=7))["tfr"] for e in ((), (event,))]
    assert month == [D("98.93"), D("99.17")]
    more = posted(otd_run("100", event, month=7))["tfr"]
    assert more - posted(otd_run("100", month=7))["tfr"] == D("4.64")


def test_the_month_has_no_minimum() -> None:
    """INPS pays a benefit in it: no 51.70 a day on what the employer pays."""
    days = tuple(WeatherStopDay(date(2026, 3, d), D("6.5")) for d in (10, 11, 12))
    codes = {i.code for i in agri_run(WeatherStopEvent(days, days_in_year=0)).issues}
    assert "inps_minimum_base_undetermined" not in codes


def test_the_hours_of_a_building_site_are_refused() -> None:
    """The CISOA has no hours past which the employer stops to advance."""
    stop = WeatherStopDay(date(2026, 3, 10), D("6.5"))
    with pytest.raises(InvalidInputError, match="building site") as error:
        agri_run(WeatherStopEvent((stop,), D(10), days_in_year=0))
    assert error.value.field == "WeatherStopEvent.pending_hours"
    assert error.value.feature == "weather_stop"


@pytest.mark.parametrize(
    ("other", "used", "name"),
    [(True, None, "other_cause"), (True, 3, "other_cause"), (False, 0, "days_in_year")],
)
def test_a_building_site_refuses_the_facts_of_a_farm(
    name: str, used: int | None, *, other: bool
) -> None:
    """The integration of ANCE is that of the weather, by the hour."""
    with pytest.raises(InvalidInputError, match="CISOA of a farm") as error:
        building_payslip(
            "edilizia-ance 3 operaio",
            hours=168,
            events=(_stop(3, 10, "8", other=other, used=used),),
        )
    assert error.value.field == f"WeatherStopEvent.{name}"
    assert error.value.feature == "weather_stop"


@pytest.mark.parametrize(
    ("month", "day", "reason"),
    [
        (3, 8, "no CISOA is due on a Sunday (2026-03-08)"),
        (6, 2, "no CISOA is due on a paid holiday (2026-06-02)"),
    ],
    ids=["sunday", "republic_day"],
)
def test_a_day_the_employer_pays_anyway(month: int, day: int, reason: str) -> None:
    """A Sunday and a holiday are no day of CISOA."""
    with pytest.raises(InvalidInputError) as error:
        agri_run(_stop(month, day, used=0), month=month)

    assert str(error.value) == f"{_FIELD}: {reason}"
    assert (error.value.field, error.value.feature) == (_FIELD, "weather_stop")


def test_a_fixed_term_worker_outside_the_months_inps_pays() -> None:
    """In March a fixed term has no CISOA."""
    with pytest.raises(InvalidInputError) as error:
        otd_run("100", _stop(3, 10, used=0))

    assert str(error.value) == (
        f"{_FIELD}: a fixed-term worker has the CISOA only for the weather stops "
        "from 2026-07-01 to the eve of 2027-01-01: leave the hours out of those "
        "worked"
    )
    assert (error.value.field, error.value.feature) == (_FIELD, "weather_stop")
