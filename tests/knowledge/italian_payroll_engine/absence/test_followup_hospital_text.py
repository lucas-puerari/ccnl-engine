"""Amount boundaries in the signed hospital and therapy clauses."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import SeniorityFact, SenioritySource, WorkerCategory
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

_CEMENT = "cemento-calce-gesso-industria"
_CONFAPI = "materiali-costruzione-lapidei-confapi"
_GLASS = "vetro-meccanizzato-assovetro"
_TLC = "telecomunicazioni-asstel"
_ROAD = "autostrade-trafori"
_POLICE = "forze-polizia-ordinamento-civile"
_DAY = timedelta(days=1)
_WAGE = Decimal(100)


def _treatment(
    agreement: str,
    episode: SicknessEpisode,
    *history: SicknessEpisode,
    sector: str | None = None,
    hired: date = date(2024, 1, 1),
) -> CumulativeTreatment:
    work = bundled_repository().load_ccnl(agreement).work_rules
    assert work is not None
    rules = (
        work.sickness_rules
        if sector is None
        else work.subsector_rules[sector].sickness_rules
    )
    assert rules is not None
    assert rules.cumulation is not None
    return CumulativeTreatment(
        rules,
        rules.cumulation,
        episode,
        history,
        SicknessWorker(
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
        ),
    )


def _restart(
    agreement: str,
    first: date,
    count: int,
    *,
    sector: str | None = None,
    hired: date = date(2024, 1, 1),
) -> None:
    prior = SicknessEpisode("prior", first, first + (count - 1) * _DAY)
    start = prior.ended_on + 5 * _DAY
    day_30 = start + 29 * _DAY
    stay = SicknessEpisode("stay", start, day_30, hospital_stays=((start, day_30),))
    treatment = _treatment(agreement, stay, prior, sector=sector, hired=hired)
    assert treatment.paid_rate(day_30 - _DAY) * _WAGE == 50
    expected = (
        50 if first.year == day_30.year and prior.ended_on.year == first.year else 100
    )
    assert treatment.paid_rate(day_30) * _WAGE == expected
    assert treatment.comporto_count(day_30) == count + 30


@pytest.mark.census("cemento-calce-gesso-industria")
@pytest.mark.parametrize("first", [date(2025, 1, 1), date(2025, 5, 1)])
def test_cement_restart(first: date) -> None:
    """Day 30 pays 100 unless 240 full-pay days were used in that year."""
    _restart(_CEMENT, first, 240)


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
@pytest.mark.parametrize(
    ("hired", "count"), [(date(2024, 1, 1), 180), (date(2010, 1, 1), 240)]
)
@pytest.mark.parametrize("first", [date(2025, 1, 1), date(2025, 7, 1)])
def test_confapi_cement_restart(hired: date, count: int, first: date) -> None:
    """Cemento has two respective annual ceilings, 180 and 240 days."""
    _restart(_CONFAPI, first, count, sector="cemento", hired=hired)


@pytest.mark.census("vetro-meccanizzato-assovetro")
def test_glass_suspension() -> None:
    """The first 20 stay days leave 270 protection days used, the next day is unpaid."""
    start = date(2025, 1, 1)
    first_end = start + 249 * _DAY
    first = SicknessEpisode(
        "first", start, first_end, hospital_stays=((start, start + 19 * _DAY),)
    )
    later = first_end + 2 * _DAY
    second = SicknessEpisode(
        "second", later, later + 40 * _DAY, hospital_stays=((later, later + 40 * _DAY),)
    )
    treatment = _treatment(_GLASS, second, first)
    assert treatment.comporto_count(later + 39 * _DAY) == 270
    paid = treatment.day(40, later + 39 * _DAY)
    assert not paid.beyond_comporto
    assert paid.rate * _WAGE == 50
    assert treatment.day(41, later + 40 * _DAY).beyond_comporto


@pytest.mark.census("telecomunicazioni-asstel")
@pytest.mark.parametrize(
    ("certified", "last"),
    [(None, 485), (SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY, 605)],
)
def test_telecom_extension(certified: SeriousIllnessKind | None, last: int) -> None:
    """Days 366 to 485 (or 605 with certification) pay half, not zero."""
    start = date(2025, 1, 1)
    end = start + last * _DAY
    event = SicknessEpisode("sick", start, end, serious_illness_kind=certified)
    treatment = _treatment(_TLC, event)
    paid = treatment.day(last, end - _DAY)
    assert not paid.beyond_comporto
    assert paid.rate * _WAGE == 50
    assert treatment.day(last + 1, end).beyond_comporto


@pytest.mark.census("autostrade-trafori")
def test_motorway_allowance() -> None:
    """Day six and the next workday after discharge: 2.58 + 2.58 x 80% = 4.64."""
    start = date(2026, 7, 1)
    event = SicknessEpisode(
        "stay", start, start + 6 * _DAY, hospital_stays=((start, start + 5 * _DAY),)
    )
    paid = run(
        "regular",
        7,
        ccnl=_ROAD,
        employment={"level_code": "C", "roles": frozenset({"canteen_replacement"})},
        events=(event,),
    )
    assert amount(paid, "_daily_allowance") == Decimal("4.64")


@pytest.mark.census("forze-polizia-ordinamento-civile")
def test_police_certified_service() -> None:
    """After 549 ordinary days, a certified stay and therapy each pay 100."""
    start = date(2024, 1, 1)
    end = start + 548 * _DAY
    prior = SicknessEpisode("prior", start, end)
    first = end + 2 * _DAY
    last = first + _DAY
    episode = SicknessEpisode(
        "certified",
        first,
        last,
        serious_illness=True,
        hospital_stays=((first, first),),
        excluded_comporto_days=(last,),
    )
    treatment = _treatment(_POLICE, episode, prior)
    assert treatment.comporto_count(last) == 549
    assert treatment.chain_days(last) == 0
    for day in (first, last):
        paid = treatment.day(1, day)
        assert not paid.beyond_comporto
        assert paid.rate * _WAGE == 100


@pytest.mark.census("forze-polizia-ordinamento-civile")
def test_police_recognised_service_injury() -> None:
    """Keep the fixed pay even when ordinary health leave is at half pay.

    D.P.R. 57/2022 art. 29 p. 44: fixed and continuing pay, so the stipend and
    the pensionable allowance, 1,801.53 + 617.52 = 2,419.05; half is 1,209.53.
    """
    first = date(2026, 3, 1)
    start = first - 366 * _DAY
    employment = {"level_code": "AGENTE", "category": WorkerCategory.IMPIEGATO}
    health = SicknessEpisode("leave", start, date(2026, 3, 31))
    recognised = run(
        "regular",
        3,
        ccnl=_POLICE,
        employment=employment,
        events=(replace(health, service_cause=True),),
    )
    unrecognised = run(
        "regular", 3, ccnl=_POLICE, employment=employment, events=(health,)
    )
    assert recognised.period_gross - recognised.unpaid_absence_deduction == Decimal(
        "2419.05"
    )
    assert unrecognised.period_gross - unrecognised.unpaid_absence_deduction == Decimal(
        "1209.53"
    )


@pytest.mark.census("cemento-calce-gesso-industria")
@pytest.mark.parametrize("well", [True, False], ids=["well-gap", "full-pay-ended"])
def test_cement_elapsed_restarts(well: bool) -> None:
    """Six well months or 12 since full pay ended raise the next day to 100."""
    first = date(2024, 1, 1)
    prior = SicknessEpisode("prior", first, first + 239 * _DAY)
    when = date(2025, 3, 1) if well else date(2025, 9, 1)
    intervening = (
        ()
        if well
        else tuple(
            SicknessEpisode(str(i), d, d)
            for i, d in enumerate((
                date(2024, 11, 1),
                date(2025, 3, 1),
                date(2025, 7, 1),
            ))
        )
    )
    event = SicknessEpisode("new", when, when)
    treatment = _treatment(_CEMENT, event, prior, *intervening)
    assert treatment.paid_rate(when) * _WAGE == 100
    assert treatment.comporto_count(when) == 241 + len(intervening)
