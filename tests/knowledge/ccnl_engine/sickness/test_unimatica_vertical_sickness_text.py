"""Informatica PMI (Unimatica): the sickness of a vertical part time.

Text signed on 9 July 2018, art. 27, declaration on record (p. 26): the job is
kept "per n° 325 gg. in caso di prestazione su 5 gg.", the days paid are 129 in
place of 180 and 86 in place of 120, "riproporzionando le durate predette
attraverso l'applicazione della percentuale di rapporto tra l'orario di lavoro
individuale e l'orario di lavoro pieno".

Level 5, Monday to Wednesday, 23.4 hours of 39: 60%.  Whole pay for 77 agreed
days (77.4), half up to 129, the job kept for 195.  The illness of Monday 8
June 2026 to Tuesday 30 has eleven agreed days.  An impiegato of industry has
no INPS sick pay; the engine spreads the 991.18 of the absence evenly on its
17 weekdays, 58.30 each.

- After six illnesses of 28 days, 72 agreed days less 1 April and 1 May 2024,
  70 count: the whole pay reaches the seventh of the eleven, 22 June.  Eleven
  weekdays whole, six at a half: 816.27.
- By the calendar the 168 days would leave twelve more, to 19 June: 787.12.
- After eleven illnesses 127 count: two days more at a half, 58.31, then no
  pay with the job kept.  By the calendar the half went on: 495.59.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.events import SicknessEpisode
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)

_ID = "informatica-pmi-unimatica"
_DAY, _OFF = Decimal("7.8"), Decimal(0)
_HIRED = date(2020, 1, 1)
_VERTICAL = WorkPattern((_DAY, _DAY, _DAY, _OFF, _OFF, _OFF, _OFF))

pytestmark = pytest.mark.census("informatica-pmi-unimatica")


def _episode(first: date, days: int) -> SicknessEpisode:
    return SicknessEpisode(
        f"e{first.isoformat()}",
        first,
        first + timedelta(days=days - 1),
        hospital_stays=(),
        serious_illness=False,
        excluded_comporto_days=(),
    )


@pytest.mark.parametrize(
    ("earlier", "pattern", "expected"),
    [
        pytest.param(6, _VERTICAL, "816.27", id="six-illnesses"),
        pytest.param(6, None, "787.12", id="six-by-the-calendar"),
        pytest.param(11, _VERTICAL, "58.31", id="eleven-illnesses"),
        pytest.param(11, None, "495.59", id="eleven-by-the-calendar"),
    ],
)
def test_the_days_agreed_set_the_pay(
    earlier: int, pattern: WorkPattern | None, expected: str
) -> None:
    """The table of the declaration in place of 180 days and six months."""
    past = tuple(
        _episode(date(2024, 1, 8) + timedelta(days=35 * n), 28) for n in range(earlier)
    )
    zero = PeriodState.zero()
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code="5",
                contract_type=Permanent(),
                category=WorkerCategory.IMPIEGATO,
                roles=frozenset(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(_DAY * 3),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
                full_time_week_days=5,
                work_pattern=pattern,
            ),
            employer=EmployerProfile(headcount=Headcount(60)),
            facts=PeriodFacts(events=(_episode(date(2026, 6, 8), 23),)),
            opening_state=replace(
                zero, accrual=replace(zero.accrual, sickness_episodes=past)
            ),
        )
    )

    paid = sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id.endswith(("_evt0_intg", "_evt0_crnz"))
        ),
        Decimal(0),
    )
    assert paid == Decimal(expected)
    assert not [i for i in result.issues if i.code == "sickness_beyond_comporto"]
