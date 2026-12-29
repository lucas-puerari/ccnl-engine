"""Commercio arts. 88-90 and 192, PDF pp. 95 and 211: absences in part time.

Art. 88: the treatment of the part-time worker is proportional to "il
rapporto fra orario settimanale o mensile ridotto ed il corrispondente
orario intero"; art. 90: its daily quota is the monthly amount "per il
divisore convenzionale 26"; art. 89: in a horizontal part time the comporto
"è fissato ... in 180 giorni di calendario indipendentemente dalla durata
giornaliera dell'orario di lavoro"; art. 192 applies arts. 88, 89 and 190
to the injury too.

Level 4 impiegato, July 2026, 20 hours of 40: every amount of a sickness
or an injury from 6 to 31 July is half the full-time one, within two cents of
rounding (an integration is a rounded target less a rounded indemnity).
After 180 days of sickness from 1 January, a new episode in July is past
the comporto.

Art. 89 c. 3: in a vertical or mixed part time the job is kept "per un
periodo massimo non superiore alla metà delle giornate lavorative concordate
fra le parti in un anno solare", the 365 days that end on the sick day.  Eight
hours on Monday, Wednesday and Friday: 157 such days in the 365 to 6 or to 8
July 2026, less 15 August, 8 and 26 December, Easter Monday and 1 May, 152
agreed days, half of them 76.  Sick from 1 January to 29 June, the worker
has 75 of them behind; sick again from Monday 6 to Friday 10 July, Monday is
the 76th, within the comporto and paid; Tuesday is not an agreed day and
moves nothing; Wednesday is the 77th, past it.
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessEpisode

_ROUNDING = Decimal("0.02")


def _july(
    event: object,
    hours: int | None,
    opening: PeriodState | None = None,
    pattern: WorkPattern | None = None,
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=7),
            payment_date=date(2026, 7, 27),
            ccnl_id="commercio-confcommercio",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            opening_state=opening or PeriodState.zero(),
            events=(event,),  # type: ignore[arg-type]
            employment_period=EmploymentPeriod(date(2020, 1, 1), None),
            weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=None if hours is None else WeeklyHours(Decimal(40)),
            work_pattern=pattern,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _amounts(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt" in i.item_id
    }


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("event", "kinds"),
    [
        (
            SicknessEpisode("july", date(2026, 7, 6), date(2026, 7, 31)),
            {"abs", "inps", "intg", "crnz"},
        ),
        (WorkInjuryEvent(date(2026, 7, 6), date(2026, 7, 31)), {"abs", "intg", "crnz"}),
    ],
    ids=["sickness", "injury"],
)
def test_a_half_time_worker_takes_half_of_every_amount(
    event: object, kinds: set[str]
) -> None:
    """Art. 88: each amount in the ratio of the hours, 20 of 40."""
    full, part = _amounts(_july(event, None)), _amounts(_july(event, 20))

    assert set(full) == set(part) == kinds
    assert all(abs(part[k] - full[k] / 2) <= _ROUNDING for k in kinds), (full, part)


@pytest.mark.census("commercio-confcommercio")
def test_the_horizontal_comporto_is_180_days() -> None:
    """Art. 89: 180 calendar days whatever the daily hours."""
    earlier = SicknessEpisode("earlier", date(2026, 1, 1), date(2026, 6, 29))
    zero = PeriodState.zero()
    opening = replace(
        zero,
        accrual=replace(
            zero.accrual,
            sickness_episodes=(earlier,),
            sickness_known_from=date(2026, 1, 1),
        ),
    )
    result = _july(
        SicknessEpisode("july", date(2026, 7, 6), date(2026, 7, 10)), 20, opening
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]

    assert (earlier.ended_on - earlier.started_on).days + 1 == 180
    assert "beyond_comporto" in str(decision.inputs["segments"])
    assert "intg" not in _amounts(result)


def _past_june(pattern: WorkPattern | None) -> str:
    earlier = SicknessEpisode("earlier", date(2026, 1, 1), date(2026, 6, 29))
    zero = PeriodState.zero()
    opening = replace(
        zero,
        accrual=replace(
            zero.accrual,
            sickness_episodes=(earlier,),
            sickness_known_from=date(2026, 1, 1),
        ),
    )
    july = SicknessEpisode("july", date(2026, 7, 6), date(2026, 7, 10))
    result = _july(july, 24, opening, pattern)
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    return str(decision.inputs["segments"])


@pytest.mark.census("commercio-confcommercio")
def test_the_vertical_comporto_is_half_the_agreed_days() -> None:
    """Art. 89 c. 3: the 77th sick day of 152 agreed days is past it."""
    eight, off = Decimal(8), Decimal(0)
    pattern = WorkPattern(weekday_hours=(eight, off, eight, off, eight, off, off))

    vertical, horizontal = _past_june(pattern), _past_june(None)

    assert "2026-07-06..2026-07-07:carenza:index=1:units=2:inps=0:worker=1" in vertical
    assert "2026-07-08..2026-07-08:carenza:index=3:units=1:inps=0:worker=0" in vertical
    assert (
        "2026-07-06..2026-07-08:carenza:index=1:units=3:inps=0:worker=0" in horizontal
    )
