"""Legno-arredamento industria, artt. 76, 95 and 111 as renewed on 3 September 2026.

FILCA CISL text of the renewal, PDF pp. 43-49:

- operai (art. 76 B) and intermedi (art. 95): "dal quarto al centottantesimo
  giorno: una integrazione [...] fino al 100% della normale retribuzione";
  then "un'indennità pari al 50% della normale retribuzione per il periodo
  di malattia eccedente il centottantesimo giorno compiuto e fino al
  termine del periodo di conservazione del posto";
- every category: "conservazione del posto, in un periodo di 30 mesi
  consecutivi (pari a 910 giorni di calendario) per un massimo di 13 mesi
  [...] pari a 395 giorni di calendario";
- impiegati and quadri (art. 111): "l'intera normale retribuzione per i
  primi sei mesi e [...] la metà della normale retribuzione per i mesi
  successivi", the absences of 30 months "cumulabili agli effetti del
  raggiungimento dei termini massimi di conservazione del posto e del
  trattamento economico": 183 days in full over the 910.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

pytestmark = pytest.mark.census("legno-arredamento-federlegno")

_START = date(2026, 1, 1)
_HALF = Decimal("0.50")


def _rules(category: WorkerCategory | None = None) -> SicknessRules:
    work = load_ccnl("legno-arredamento-federlegno").work_rules
    assert work is not None
    rules = (
        work.sickness_rules
        if category is None
        else work.sickness_rules_by_category[category]
    )
    assert rules is not None
    return rules


def _on(n: int) -> date:
    return _START + timedelta(days=n - 1)


def _operaio(
    number: int, episode: SicknessEpisode, earlier: tuple[SicknessEpisode, ...] = ()
) -> tuple[Decimal, bool]:
    pay = SickPayRules(load_sick_pay_rates(), True, _rules())
    day = pay.treatment(episode, SicknessHistory((*earlier, episode)))(
        number, episode.started_on + timedelta(days=number - 1)
    )
    return day.rate, day.beyond_comporto


@pytest.mark.parametrize(
    ("number", "expected"),
    [(180, (Decimal(1), False)), (181, (_HALF, False)), (395, (_HALF, False))],
    ids=["day-180", "day-181", "day-395"],
)
def test_operai_full_to_day_180_then_half(
    number: int, expected: tuple[Decimal, bool]
) -> None:
    """One long illness: 100% to day 180, 50% to the comporto."""
    assert _operaio(number, SicknessEpisode("a", _START, _on(500))) == expected


def test_operai_past_the_comporto_on_day_396() -> None:
    """Day 396 of one illness is past the 395 days."""
    assert _operaio(396, SicknessEpisode("a", _START, _on(500)))[1]


@pytest.mark.parametrize(
    ("number", "beyond"),
    [(95, False), (96, True)],
    ids=["day-95", "day-96"],
)
def test_operai_comporto_over_two_illnesses(number: int, *, beyond: bool) -> None:
    """300 sick days, then a new illness: past the 395 on its day 96."""
    earlier = SicknessEpisode("a", _START, _on(300))
    later = SicknessEpisode("b", _on(401), _on(600))

    assert _operaio(number, later, (earlier,))[1] is beyond


def _impiegato(
    number: int, episode: SicknessEpisode, earlier: tuple[SicknessEpisode, ...] = ()
) -> tuple[Decimal, bool]:
    rules = _rules(WorkerCategory.IMPIEGATO)
    assert rules.cumulation is not None
    seniority = SeniorityFact(60, episode.started_on, SenioritySource.PAYSLIP)
    treatment = CumulativeTreatment(
        rules, rules.cumulation, episode, earlier, SicknessWorker(seniority=seniority)
    )
    day = treatment.day(number, episode.started_on + timedelta(days=number - 1))
    return day.rate, day.beyond_comporto


@pytest.mark.parametrize(
    ("number", "expected"),
    [
        (183, (Decimal(1), False)),
        (184, (_HALF, False)),
        (395, (_HALF, False)),
        (396, (_HALF, True)),
    ],
    ids=["day-183", "day-184", "day-395", "day-396"],
)
def test_impiegati_six_months_full_then_half(
    number: int, expected: tuple[Decimal, bool]
) -> None:
    """One long illness: 183 days in full, 50% to the comporto of 395."""
    assert _impiegato(number, SicknessEpisode("a", _START, _on(500))) == expected


@pytest.mark.parametrize(
    ("number", "rate"),
    [(33, Decimal(1)), (34, _HALF)],
    ids=["day-33", "day-34"],
)
def test_impiegati_pay_cumulated_over_30_months(number: int, rate: Decimal) -> None:
    """150 sick days, then a new illness: half pay from its day 34."""
    earlier = SicknessEpisode("a", _START, _on(150))
    later = SicknessEpisode("b", _on(301), _on(400))

    assert _impiegato(number, later, (earlier,)) == (rate, False)


def test_quadri_take_the_impiegati_rules() -> None:
    """Art. 111 covers impiegati and quadri alike."""
    assert _rules(WorkerCategory.QUADRO) == _rules(WorkerCategory.IMPIEGATO)
