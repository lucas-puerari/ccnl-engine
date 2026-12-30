"""Hand oracles: Unionchimica art. 45, the chain counted in working days.

Up to six years of service 65 working days are in full.  The pay starts anew
after 120 days without illness, or with an episode from 12 months after the
full pay ended; it never counts days older than the last 1,095.

- Ill from 1 September to 25 November 2025, 62 working days.  Ill again from
  Thursday 8 to Wednesday 14 January 2026: 8, 9 and 12 January use the three
  days left, so the full pay ends on 13 January, five calendar days after the
  first.  Three weeks of illness less than 120 days apart keep the chain; an
  illness of 12 January 2027 has 62 + 5 + 4 + 5 + 5 = 81 days before it, one of
  13 January 2027 none.
- A week of illness every 14 weeks, twelve times before 14 September 2026: 93
  days between two of them.  The twelve weeks are 59 working days, 1 November
  2024 a holiday; the oldest, of June 2023, is out of the last 1,095 days.
  54 + 11 are the days in full: 29 September, the twelfth working day.
"""

from datetime import date, timedelta

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.models import SicknessEpisode

_WORKER = SicknessWorker(
    seniority=SeniorityFact(
        months=12, as_of=date(2026, 1, 1), source=SenioritySource.EMPLOYER_RECORDS
    ),
    holidays=load_national_holidays(),
)


def _ill(first: date, last: date) -> SicknessEpisode:
    return SicknessEpisode(first.isoformat(), first, last)


def _treatment(
    episode: SicknessEpisode, *earlier: SicknessEpisode
) -> CumulativeTreatment:
    agreement = load_ccnl("chimica-affini-pmi-unionchimica")
    assert agreement.work_rules is not None
    rules = agreement.work_rules.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    return CumulativeTreatment(rules, rules.cumulation, episode, earlier, _WORKER)


_CHAIN = (
    _ill(date(2025, 9, 1), date(2025, 11, 25)),
    _ill(date(2026, 1, 8), date(2026, 1, 14)),
    _ill(date(2026, 4, 27), date(2026, 4, 30)),
    _ill(date(2026, 8, 3), date(2026, 8, 7)),
    _ill(date(2026, 11, 2), date(2026, 11, 6)),
)


@pytest.mark.parametrize(
    ("day", "chain"),
    [
        (date(2027, 1, 12), (81, date(2025, 9, 1))),
        (date(2027, 1, 13), (0, date(2027, 1, 13))),
    ],
    ids=["the-day-before", "twelve-months"],
)
def test_the_pay_starts_anew_twelve_months_after_the_full_pay(
    day: date, chain: tuple[int, date]
) -> None:
    """The full pay ended on the fourth working day of January 2026."""
    treatment = _treatment(_ill(day, day), *_CHAIN)

    assert treatment.chain == chain
    assert treatment.chain_days(day) == chain[0] + 1


@pytest.mark.parametrize(
    ("day", "count"),
    [(date(2026, 3, 25), 63), (date(2026, 3, 26), 1)],
    ids=["119-days", "120-days"],
)
def test_the_pay_starts_anew_after_120_days(day: date, count: int) -> None:
    """26 November to 25 March are 5 + 31 + 31 + 28 + 25 = 120 days."""
    treatment = _treatment(_ill(day, day), _CHAIN[0])

    assert treatment.chain_days(day) == count


def test_the_days_out_of_the_window_do_not_count() -> None:
    """The chain holds the week of June 2023, the window does not."""
    first = date(2026, 9, 14)
    weeks = [first - timedelta(days=98 * n) for n in range(12, 0, -1)]
    earlier = [_ill(week, week + timedelta(days=4)) for week in weeks]
    treatment = _treatment(_ill(first, date(2026, 9, 30)), *earlier)

    assert treatment.chain == (59, date(2023, 6, 26))
    assert treatment.chain_days(first) == 55
    assert treatment.first_reduced() == date(2026, 9, 29)
