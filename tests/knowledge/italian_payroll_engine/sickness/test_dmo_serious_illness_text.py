"""DMO arts. 78, 175 and 176: the comporto past the 180 days, and by halves.

Testo Unico of 29 September 2025.

- Art. 175 c. 3 (PDF p. 53) lets a worker with a "patologia grave e
  continuativa che comporti terapie salvavita" stay away past the 180 days;
  art. 176: "i primi 60 giorni [...] saranno indennizzati nella misura prevista
  al n. 3 lett. b) dell'art. 170", 100% of the net pay.  Ill from 1 January
  2026, days 181 to 240 are paid and day 241 is past the comporto.
- Art. 78 c. 3 (p. 30): in a vertical part time the job is kept for a period
  "non superiore alla metà delle giornate lavorative concordate fra le parti in
  un anno solare", the 365 days that end on the sick day.  Eight hours on
  Monday, Wednesday and Friday are 152 agreed days, half of them 76.  Sick from
  1 January to 29 June 2026 the worker has 75 behind; from 6 July, Monday is
  the 76th and Wednesday the 77th, past it.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.mutation.italian_payroll_engine.sickness.cumulation.year.test_serious_illness import (  # noqa: E501
    _day,
    _rules,
)

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_START = date(2026, 1, 1)


@pytest.mark.parametrize(
    ("serious", "index", "beyond", "rate"),
    [
        (False, 180, False, "1"),
        (False, 181, True, "1"),
        (True, 4, False, "0.75"),
        (True, 181, False, "1"),
        (True, 240, False, "1"),
        (True, 241, True, "1"),
    ],
)
def test_the_sixty_paid_days_of_art_176(
    *, serious: bool, index: int, beyond: bool, rate: str
) -> None:
    """Whether the day is past the comporto, and its integration rate."""
    episode = SicknessEpisode(
        "episode", _START, _START + timedelta(days=270), serious_illness=serious
    )

    assert _day(_rules("dmo-federdistribuzione"), episode, index) == (
        beyond,
        Decimal(rate),
    )


def _segments(pattern: WorkPattern | None) -> str:
    zero = PeriodState.zero()
    earlier = SicknessEpisode("earlier", _START, date(2026, 6, 29))
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=7),
            payment_date=date(2026, 7, 27),
            ccnl_id="dmo-federdistribuzione",
            level_code="IV",
            category=WorkerCategory.IMPIEGATO,
            opening_state=replace(
                zero,
                accrual=replace(
                    zero.accrual,
                    sickness_episodes=(earlier,),
                    sickness_known_from=_START,
                ),
            ),
            events=(SicknessEpisode("july", date(2026, 7, 6), date(2026, 7, 10)),),
            employment_period=EmploymentPeriod(date(2020, 1, 1), None),
            weekly_hours=WeeklyHours(Decimal(24)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            work_pattern=pattern,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    return str(decision.inputs["segments"])


def test_the_vertical_comporto_is_half_the_agreed_days() -> None:
    """The 76th day is paid and the 77th is not; horizontal, none is."""
    eight, off = Decimal(8), Decimal(0)
    vertical = _segments(
        WorkPattern(weekday_hours=(eight, off, eight, off, eight, off, off))
    )

    assert "2026-07-06..2026-07-07:carenza:index=1:units=2:inps=0:worker=1" in vertical
    assert "2026-07-08..2026-07-08:carenza:index=3:units=1:inps=0:worker=0" in vertical
    assert (
        "2026-07-06..2026-07-08:carenza:index=1:units=3:inps=0:worker=0"
        in _segments(None)
    )
