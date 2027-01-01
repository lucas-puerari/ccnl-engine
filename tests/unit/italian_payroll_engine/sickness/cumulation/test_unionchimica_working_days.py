"""Hand oracles: Unionchimica art. 45, counts in working days over 1,095 days.

Chimica-concia, up to 6 years: 65 working days at 100%, 65 at 2/3, 85 at
50%, comporto 215; over 6 years (72 months) 85, 65, 110, comporto 260.

- 1-5 June 2026 (Monday to Friday, 2 June a holiday): 4 working days on a
  five-day week, 5 on six days (6 June, a Saturday); the whole week of
  1-7 June: 4 and 5.
- An earlier illness of 1 September - 28 November 2025 (13 weeks, Monday to
  Friday, no weekday holiday) is 65 working days, 89 calendar days: a new
  illness on Monday 12 January 2026 is working day 66, paid at 2/3; at 72
  months it is still at 100%.
- With 215 working days before it, a working day in hospital is past the
  comporto count no more (the stay is left out, up to 65), and is paid 50%:
  Monday 13 January 2025, 37 days after them, is working day 216 of the pay.
- A stated life-saving therapy day leaves the comporto count, not the pay.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.limits import rules as lim
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_HOLIDAYS = load_national_holidays()
_EARLIER = SicknessEpisode("autumn", date(2025, 9, 1), date(2025, 11, 28))
_DAY = date(2026, 1, 12)


def _rules() -> tuple[SicknessRules, SicknessCumulation]:
    agreement = load_ccnl("chimica-affini-pmi-unionchimica")
    assert agreement.work_rules is not None
    rules = agreement.work_rules.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    return rules, rules.cumulation


def _worker(months: int = 0, week: int | None = None) -> SicknessWorker:
    fact = SeniorityFact(
        months=months, as_of=_DAY, source=SenioritySource.EMPLOYER_RECORDS
    )
    return SicknessWorker(seniority=fact, week_days=week, holidays=_HOLIDAYS)


def test_working_days_leave_out_the_weekend_and_the_holidays() -> None:
    """2 June is no working day; Saturday is one on a six-day week."""
    _, cumulation = _rules()
    short = lim.counter(cumulation, _worker())
    six = lim.counter(cumulation, _worker(week=6))
    first = date(2026, 6, 1)
    assert short(first, first + timedelta(days=4)) == 4
    assert short(first, first + timedelta(days=6)) == 4
    assert six(first, first + timedelta(days=6)) == 5
    assert short(first, first - timedelta(days=1)) == 0
    no_holidays = SicknessWorker(holidays=None)
    assert lim.counter(cumulation, no_holidays)(first, first + timedelta(days=6)) == 5
    calendar = cumulation.model_copy(update={"working_days": False})
    assert lim.counter(calendar, _worker())(first, first + timedelta(days=6)) == 7


@pytest.mark.census("chimica-affini-pmi-unionchimica")
def test_the_66th_working_day_is_paid_two_thirds() -> None:
    """65 earlier working days: day 66 at 2/3; at 72 months still in full."""
    rules, cumulation = _rules()
    episode = SicknessEpisode("winter", _DAY, _DAY + timedelta(days=4))
    young = CumulativeTreatment(rules, cumulation, episode, (_EARLIER,), _worker())
    assert young.window_days(_DAY) == 66
    assert young.day(1, _DAY).rate == Decimal("0.6667")
    assert young.comporto_limit() == 215
    senior = CumulativeTreatment(
        rules, cumulation, episode, (_EARLIER,), _worker(months=72)
    )
    assert senior.day(1, _DAY).rate == Decimal(1)
    assert senior.comporto_limit() == 260


@pytest.mark.census("chimica-affini-pmi-unionchimica")
def test_a_hospital_stay_past_215_keeps_the_job_at_half_pay() -> None:
    """215 working days before: a hospital day is paid 50%, not past the comporto."""
    rules, cumulation = _rules()
    start = date(2024, 2, 5)
    earlier = SicknessEpisode("long", start, date(2024, 12, 6))
    worker = _worker(months=60)
    days = lim.counter(cumulation, worker)
    assert days(earlier.started_on, earlier.ended_on) == 215
    day = date(2025, 1, 13)
    stay = SicknessEpisode("stay", day, day, hospital_stays=((day, day),))
    treatment = CumulativeTreatment(rules, cumulation, stay, (earlier,), worker)
    result = treatment.day(1, day)
    assert treatment.comporto_count(day) == 215
    assert not result.beyond_comporto
    assert result.rate == Decimal("0.5")
    plain = SicknessEpisode("plain", day, day)
    other = CumulativeTreatment(rules, cumulation, plain, (earlier,), worker)
    assert other.day(1, day).beyond_comporto


@pytest.mark.census("chimica-affini-pmi-unionchimica")
def test_a_life_saving_therapy_day_leaves_the_comporto_count() -> None:
    """The stated therapy day is out of the comporto count, still in the pay one."""
    rules, cumulation = _rules()
    therapy = SicknessEpisode("t", _DAY, _DAY, excluded_comporto_days=(_DAY,))
    treatment = CumulativeTreatment(rules, cumulation, therapy, (_EARLIER,), _worker())
    assert treatment.window_days(_DAY) == 66
    assert treatment.comporto_count(_DAY) == 65
    counted = rules.model_copy(update={"excluded_treatment_days": False})
    other = CumulativeTreatment(counted, cumulation, therapy, (_EARLIER,), _worker())
    assert other.comporto_count(_DAY) == 66
