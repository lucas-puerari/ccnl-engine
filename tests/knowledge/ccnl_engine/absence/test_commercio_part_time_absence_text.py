"""Commercio arts. 88-90 and 192, PDF pp. 94 and 209: absences in part time.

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
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.events import WorkInjuryEvent
from ccnl_engine.inputs import EmploymentPeriod, WeeklyHours
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.sickness.models import SicknessEpisode

_ROUNDING = Decimal("0.02")


def _july(
    event: object, hours: int | None, opening: PeriodState | None = None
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
