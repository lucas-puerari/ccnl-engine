"""ANIA artt. 44 and 46: the limits of a comporto counted over the chain.

Band up to 10 years: 360 days of comporto and full pay, 450 for a serious
illness; absences summed unless 120 days of work pass between them, over
the 1200 days before each day.  Stays over 15 days are left out up to 120;
from 13 May 2026 a serious illness also leaves out the stays over 7 days up
to 150 more, and the life-saving therapies add 60 days.  Apprentices keep
the job 60, 120 or 180 days by a programme over 0, 12 or 24 months.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.comporto.chain.models import (
    ApprenticeComporto,
    ChainComporto,
)
from italian_payroll_engine.sickness.comporto.models import HospitalComportoRule
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_ONE = Decimal(1)
_THERAPY = SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY
_LIMITS = ChainComporto(
    pay_over_comporto=True,
    therapy_days=60,
    serious_hospital=HospitalComportoRule(more_than_days=7, max_days=150),
    serious_from=date(2026, 5, 13),
    apprentice=(
        ApprenticeComporto(programme_months_over=0, comporto_days=60),
        ApprenticeComporto(programme_months_over=12, comporto_days=120),
        ApprenticeComporto(programme_months_over=24, comporto_days=180),
    ),
)


def _cumulation(limits: ChainComporto | None = _LIMITS) -> SicknessCumulation:
    return SicknessCumulation(
        window_years=4,
        reset_after_days=120,
        comporto_over_chain=True,
        reduced_integration_rate=Decimal(0),
        bands=(
            SicknessSeniorityBand(
                seniority_months_from=0,
                full_pay_days=360,
                comporto_days=360,
                serious_comporto_days=450,
                serious_full_pay_days=450,
                window_days=1200,
            ),
        ),
        hospital_comporto=HospitalComportoRule(more_than_days=15, max_days=120),
        chain_limits=limits,
    )


_WORKER = SicknessWorker(
    seniority=SeniorityFact(12, date(2024, 1, 1), SenioritySource.PAYSLIP)
)


def _treatment(
    episode: SicknessEpisode,
    *earlier: SicknessEpisode,
    limits: ChainComporto | None = _LIMITS,
    worker: SicknessWorker = _WORKER,
) -> CumulativeTreatment:
    cumulation = _cumulation(limits)
    rules = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        net_basis=False,
        cumulation=cumulation,
    )
    return CumulativeTreatment(rules, cumulation, episode, earlier, worker)


def _nth(treatment: CumulativeTreatment, nth: int) -> date:
    return treatment.episode.started_on + timedelta(days=nth - 1)


def test_the_chain_counts_the_1200_days_before_the_day() -> None:
    """300 days from 1 January 2022, then ten absences of 10 days.

    Each follows the previous one within 120 days, so the chain starts on
    1 January 2022; on 1 January 2026 the window starts on 20 September
    2022 and holds 38 days of the first absence, the 100 of the others and
    the day itself: 139, not 401.
    """
    starts = [
        date(2023, 2, 1),
        date(2023, 5, 20),
        date(2023, 9, 1),
        date(2023, 12, 15),
        date(2024, 4, 1),
        date(2024, 7, 15),
        date(2024, 11, 1),
        date(2025, 2, 15),
        date(2025, 6, 1),
        date(2025, 9, 15),
    ]
    earlier = (
        SicknessEpisode("a", date(2022, 1, 1), date(2022, 10, 27)),
        *(
            SicknessEpisode(f"s{i}", s, s + timedelta(days=9))
            for i, s in enumerate(starts)
        ),
    )
    episode = SicknessEpisode("e", date(2026, 1, 1), date(2026, 3, 1))
    treatment = _treatment(episode, *earlier)
    assert treatment.chain[1] == date(2022, 1, 1)
    assert treatment.window_first(date(2026, 1, 1)) == date(2022, 9, 20)
    assert treatment.comporto_count(date(2026, 1, 1)) == 139
    assert not treatment.day(1, date(2026, 1, 1)).beyond_comporto


def test_the_excluded_hospital_days_keep_the_full_pay() -> None:
    """A 30-day stay in an illness of 400 days: day 361 counts 331.

    With the pay over the comporto day 361 is paid in full, the first day
    past the full pay is day 391; without it day 361 is not integrated.
    """
    start = date(2025, 1, 1)
    stay = (start + timedelta(days=99), start + timedelta(days=128))
    episode = SicknessEpisode(
        "e", start, start + timedelta(days=399), hospital_stays=(stay,)
    )
    paid = _treatment(episode)
    assert paid.day(361, _nth(paid, 361)).rate == _ONE
    assert not paid.day(361, _nth(paid, 361)).beyond_comporto
    assert paid.day(391, _nth(paid, 391)).rate == 0
    assert paid.first_reduced() == _nth(paid, 391)
    unpaid = _treatment(episode, limits=None)
    assert unpaid.day(361, _nth(unpaid, 361)).rate == 0
    assert unpaid.first_reduced() == _nth(unpaid, 361)


@pytest.mark.parametrize(
    ("ended", "kind", "serious", "limit"),
    [
        (date(2026, 12, 31), _THERAPY, None, 510),
        (date(2026, 5, 13), _THERAPY, None, 510),
        (date(2026, 5, 12), _THERAPY, None, 450),
        (date(2026, 12, 31), None, True, 450),
        (date(2026, 12, 31), None, None, 360),
    ],
)
def test_the_life_saving_therapy_adds_two_months(
    ended: date, kind: SeriousIllnessKind | None, serious: bool | None, limit: int
) -> None:
    """450 + 60 = 510 days of comporto and full pay from 13 May 2026.

    The therapy implies the serious illness: 450 for an episode that ends
    before 13 May 2026.
    """
    episode = SicknessEpisode(
        "e",
        date(2026, 1, 1),
        ended,
        serious_illness=serious,
        serious_illness_kind=kind,
    )
    treatment = _treatment(episode)
    assert treatment.comporto_limit() == limit
    assert treatment.full_pay_limit() == limit


def test_without_chain_limits_the_therapy_adds_nothing() -> None:
    """The kind alone is not a serious illness of a CCNL without therapy days."""
    episode = SicknessEpisode(
        "e", date(2026, 1, 1), date(2026, 12, 31), serious_illness_kind=_THERAPY
    )
    assert _treatment(episode, limits=None).comporto_limit() == 360
    no_days = ChainComporto(pay_over_comporto=True)
    assert _treatment(episode, limits=no_days).full_pay_limit() == 360


def _stays_episode(serious: bool | None, *days: int) -> SicknessEpisode:
    start, stays = date(2026, 6, 1), []
    first = start
    for length in days:
        stays.append((first, first + timedelta(days=length - 1)))
        first += timedelta(days=length + 5)
    return SicknessEpisode(
        "e",
        start,
        start + timedelta(days=599),
        hospital_stays=tuple(stays),
        serious_illness=serious,
    )


@pytest.mark.parametrize(
    ("serious", "stays", "excluded"),
    [
        (True, (10, 200), 210),
        (True, (400,), 270),
        (True, (10, 8, 7), 18),
        (None, (10, 200), 120),
        (True, (16,), 16),
    ],
)
def test_the_serious_stays_add_to_the_general_ones(
    serious: bool | None, stays: tuple[int, ...], excluded: int
) -> None:
    """Stays of 10 and 200 days: 120 of the 200, then 90 + 10 more = 210.

    One stay of 400 days: 120 + 150 = 270 at most; 10 and 8 days, but not
    7: 18; an illness not serious leaves out only the 120.
    """
    episode = _stays_episode(serious, *stays)
    treatment = _treatment(episode)
    last = episode.ended_on
    assert treatment.window_days(last) - treatment.comporto_count(last) == excluded


def test_the_serious_stays_wait_for_the_renewal() -> None:
    """On 12 May 2026 a serious illness leaves out only the 120 of every one."""
    start = date(2025, 10, 1)
    stays = ((start, start + timedelta(days=9)), (date(2025, 11, 1), date(2026, 5, 19)))
    episode = SicknessEpisode(
        "e", start, date(2026, 6, 30), hospital_stays=stays, serious_illness=True
    )
    treatment = _treatment(episode)
    day = date(2026, 5, 12)
    assert treatment.window_days(day) - treatment.comporto_count(day) == 120
    day = date(2026, 5, 13)
    assert treatment.window_days(day) - treatment.comporto_count(day) == 204


def test_without_a_general_rule_the_serious_stays_count_alone() -> None:
    """No rule for every illness: the 10 and 200 days up to 150."""
    episode = _stays_episode(True, 10, 200)
    cumulation = _cumulation().model_copy(update={"hospital_comporto": None})
    rules = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        net_basis=False,
        cumulation=cumulation,
    )
    treatment = CumulativeTreatment(rules, cumulation, episode, (), _WORKER)
    last = episode.ended_on
    assert treatment.window_days(last) - treatment.comporto_count(last) == 150


@pytest.mark.parametrize(
    ("apprentice", "months", "fixed_term", "limit"),
    [
        (True, 36, False, 180),
        (True, 30, False, 180),
        (True, 24, False, 120),
        (True, 13, False, 120),
        (True, 12, False, 60),
        (True, 1, False, 60),
        (True, 0, False, 360),
        (True, None, False, 180),
        (False, 12, False, 360),
        (True, 36, True, 100),
    ],
)
def test_the_apprentice_comporto_follows_the_programme(
    apprentice: bool, months: int | None, fixed_term: bool, limit: int
) -> None:
    """Six, four or two months for three, two and one year; unstated, six.

    A fixed-term cap of 100 days still holds below them.
    """
    worker = SicknessWorker(
        seniority=_WORKER.seniority,
        apprentice=apprentice,
        programme_months=months,
        fixed_term=fixed_term,
    )
    episode = SicknessEpisode("e", date(2026, 1, 1), date(2026, 12, 31))
    cumulation = _cumulation().model_copy(update={"fixed_term_comporto_days": 100})
    rules = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        net_basis=False,
        cumulation=cumulation,
    )
    treatment = CumulativeTreatment(rules, cumulation, episode, (), worker)
    assert treatment.comporto_limit() == limit


def test_apprentice_comporti_must_increase() -> None:
    """The programme lengths are listed in increasing order."""
    with pytest.raises(ValueError, match="must increase"):
        ChainComporto(
            apprentice=(
                ApprenticeComporto(programme_months_over=12, comporto_days=120),
                ApprenticeComporto(programme_months_over=12, comporto_days=180),
            )
        )
    assert ChainComporto().apprentice_days(36) is None
