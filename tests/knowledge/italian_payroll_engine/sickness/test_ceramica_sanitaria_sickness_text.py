"""Ceramica sanitaria art. 37: sick pay and comporto.

CCNL 28 July 2014, PDF pp. 60-61, unchanged on these points by the renewals
of 2016, 2020 and 2024 save letter b):

- comporto "8 mesi [...] fino a 3 anni compiuti; 10 mesi [...] oltre i 3 e
  fino a 6 anni compiuti; 12 mesi [...] oltre i 6 anni compiuti", over 36
  months: 243, 304 and 365 days (months x 365/12);
- "a) non saranno tenuti in considerazione i periodi di ricovero
  ospedaliero fino ad un massimo di 60 giorni complessivi di calendario";
  b) as amended on 22 July 2024 (p. 4): the days of the life-saving
  therapies of "patologie oncologiche, Sclerosi Laterale Amiotrofica (SLA),
  Parkinson e Alzheimer [...] fino ad un massimo di periodo pari al 100% del
  periodo di comporto spettante";
- the employer tops up to "la retribuzione di fatto netta per i primi 3
  mesi; al 66% per i 3 mesi successivi e al 50% per gli ultimi 2 mesi"; 4,
  3 and 3 months; 7 and 5 months: days 1-91, 92-183, 184-243; 1-122,
  123-213, 214-304; 1-213, 214-365;
- the 50% periods "sono prolungati di un ulteriore numero di giornate pari
  a quelle di ricovero ospedaliero (fino ad un massimo di 60 giorni)": the
  therapy days keep the job, not the pay;
- the treatment "ricomincia 'ex novo' in caso di malattia intervenuta dopo
  un periodo di due mesi di effettiva prestazione" (61 days).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )
    from italian_payroll_engine.sickness.integration.models import SicknessRules

pytestmark = pytest.mark.census("ceramica-sanitaria-stoviglieria-confindustria")

_START = date(2026, 1, 1)


def _rules() -> tuple[SicknessRules, SicknessCumulation]:
    rules = load_ccnl("ceramica-sanitaria-stoviglieria-confindustria").work_rules
    assert rules is not None
    sick = rules.sickness_rules
    assert sick is not None
    assert sick.cumulation is not None
    return sick, sick.cumulation


_SICK, _CUMULATION = _rules()

#: A treatment step: its first day, the rate and whether it is past the comporto.
Step = tuple[int, Decimal, bool]


def _day(n: int) -> date:
    """Return day ``n`` of the sickness, the first being 1.

    Returns:
        The date.
    """
    return _START + timedelta(days=n - 1)


def _episode(
    first: int,
    last: int,
    stay: tuple[int, int] | None = None,
    therapy: range = range(0),
) -> SicknessEpisode:
    return SicknessEpisode(
        f"e{first}",
        _day(first),
        _day(last),
        hospital_stays=None if stay is None else ((_day(stay[0]), _day(stay[1])),),
        excluded_comporto_days=tuple(_day(n) for n in therapy) or None,
        serious_illness=bool(therapy) or None,
    )


def _treatment(
    episode: SicknessEpisode,
    months: int = 12,
    earlier: tuple[SicknessEpisode, ...] = (),
) -> CumulativeTreatment:
    seniority = SeniorityFact(months, episode.started_on, SenioritySource.PAYSLIP)
    return CumulativeTreatment(
        _SICK, _CUMULATION, episode, earlier, SicknessWorker(seniority=seniority)
    )


def _steps(episode: SicknessEpisode, months: int = 12) -> list[Step]:
    """Return the days on which the rate or the comporto changes.

    Returns:
        The first day of each step, its rate and whether it is past the
        comporto.
    """
    treatment = _treatment(episode, months)
    steps: list[Step] = []
    length = (episode.ended_on - episode.started_on).days + 1
    for n in range(1, length + 1):
        day = treatment.day(n, episode.started_on + timedelta(days=n - 1))
        if not steps or steps[-1][1:] != (day.rate, day.beyond_comporto):
            steps.append((n, day.rate, day.beyond_comporto))
    return steps


_FULL, _TWO_THIRDS, _HALF = Decimal(1), Decimal("0.66"), Decimal("0.50")


def test_the_comporto_by_seniority_over_36_months() -> None:
    """8, 10, 12 months up to 3, to 6 and beyond 6 years, x 365/12."""
    assert _CUMULATION.window_years == 3
    assert [(b.seniority_months_from, b.comporto_days) for b in _CUMULATION.bands] == [
        (0, 243),
        (36, 304),
        (72, 365),
    ]


@pytest.mark.parametrize(
    ("months", "steps"),
    [
        (12, [(1, _FULL, False), (92, _TWO_THIRDS, False), (184, _HALF, False)]),
        (48, [(1, _FULL, False), (123, _TWO_THIRDS, False), (214, _HALF, False)]),
        (96, [(1, _FULL, False), (214, _HALF, False)]),
    ],
    ids=["up-to-3-years", "3-to-6-years", "over-6-years"],
)
def test_the_pay_steps_up_to_the_comporto(months: int, steps: list[Step]) -> None:
    """3/3/2, 4/3/3 and 7/5 months of net pay at 100, 66 and 50%."""
    comporto = {12: 243, 48: 304, 96: 365}[months]
    assert _SICK.net_basis
    assert _steps(_episode(1, 400), months) == [*steps, (comporto + 1, _HALF, True)]


@pytest.mark.parametrize(
    ("stay", "end"),
    [((1, 90), 303), ((11, 40), 273)],
    ids=["stay-of-90", "stay-of-30"],
)
def test_hospital_stays_prolong_the_half_pay_and_the_comporto(
    stay: tuple[int, int], end: int
) -> None:
    """The stays, up to 60 days, add as many days at 50% to the comporto."""
    steps = _steps(_episode(1, 400, stay))

    assert steps[-2:] == [(184, _HALF, False), (end + 1, _HALF, True)]


@pytest.mark.parametrize(
    ("months", "comporto"),
    [(12, 243), (48, 304), (96, 365)],
    ids=["8-months", "10-months", "12-months"],
)
def test_therapy_days_keep_the_job_not_the_pay(months: int, comporto: int) -> None:
    """400 days of therapy: left out up to the comporto, and unpaid."""
    steps = _steps(_episode(1, 900, therapy=range(1, 401)), months)

    assert steps[-2:] == [
        (comporto + 1, Decimal(0), False),
        (2 * comporto + 1, _HALF, True),
    ]


def test_the_stays_and_the_therapies_add_up() -> None:
    """90 days in hospital and 100 of therapy: 60 + 100 days left out."""
    episode = _episode(1, 450, (1, 90), range(101, 201))

    assert _steps(episode)[-3:] == [
        (184, _HALF, False),
        (304, Decimal(0), False),
        (404, _HALF, True),
    ]


@pytest.mark.parametrize(
    ("gap", "rate"),
    [(61, _FULL), (60, _TWO_THIRDS)],
    ids=["after-two-months", "before-two-months"],
)
def test_the_pay_starts_anew_after_two_months_of_work(gap: int, rate: Decimal) -> None:
    """100 sick days, then 61 days of work: the next illness is paid in full."""
    earlier = _episode(1, 100)
    start = 100 + gap + 1
    later = _episode(start, start + 9)

    assert _treatment(later, earlier=(earlier,)).day(101, later.started_on).rate == rate
