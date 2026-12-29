"""Informatica PMI (Unimatica): the sickness of a vertical part time.

Text signed on 9 July 2018, art. 27, declaration on record (p. 26): the job is
kept "per n° 325 gg. in caso di prestazione su 5 gg.", the days paid whole are 129
in place of 180, "riproporzionando le durate predette attraverso l'applicazione
della percentuale di rapporto tra l'orario di lavoro individuale e l'orario di
lavoro pieno".  The half lasts the six months of the article (p. 75), 129 days
more, where the table still gives 86: the 120 days that the CCNL of 2006 paid,
with the same table beside them, before the renewal of 2018.  A reading.

Level 5, Monday to Wednesday, 23.4 hours of 39: 60%.  Whole pay for 77 agreed
days (77.4), half up to 154 (154.8), the job kept for 195.  The illness of Monday
8 June 2026 to Tuesday 30 has eleven agreed days.  An impiegato of industry has
no INPS sick pay.

Limit, declared in the file: the agreed days set the treatment, but the engine
spreads the 991.18 of the absence evenly on its 17 weekdays, 58.30 each, not on
the eleven agreed days, 90.11 each.

- After six illnesses of 28 days, 72 agreed days less 1 April and 1 May 2024,
  70 count: the whole pay reaches the seventh of the eleven, 22 June.  Eleven
  weekdays whole, six at a half: 816.27.
- By the calendar the 168 days would leave twelve more, to 19 June: 787.12.
- After eleven illnesses 127 count: all at a half, 495.59.  On the 86 days as
  the table prints them two days alone, 58.31.
- After thirteen illnesses 151 count: the first three agreed days at a half, the
  five weekdays of that week, 145.77; then no pay, the job kept.  By the
  calendar one day at a half, 29.16, and then past the twelve months.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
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
        pytest.param(11, _VERTICAL, "495.59", id="eleven-illnesses"),
        pytest.param(13, _VERTICAL, "145.77", id="thirteen-illnesses"),
        pytest.param(13, None, "29.16", id="thirteen-by-the-calendar"),
    ],
)
def test_the_days_agreed_set_the_pay(
    earlier: int, pattern: WorkPattern | None, expected: str
) -> None:
    """The agreed days in place of 180 days, six and twelve months."""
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
    beyond = "sickness_beyond_comporto" in {i.code for i in result.issues}
    assert beyond == (earlier == 13 and pattern is None)
