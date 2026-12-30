"""Occhiali e occhialeria artt. 24, 52, 77 and 93 (text of 10 June 2021).

Art. 77 (operai, and the apprentice in art. 24): "dal 1° al 3° giorno di
malattia, il 50% della retribuzione normale di fatto; — dal 4° al 180°
giorno di malattia, il 100% della retribuzione netta normale di fatto";
then "una integrazione pari al 70% della retribuzione normale di fatto per
il periodo di malattia eccedente il 6° mese compiuto e fino al termine del
periodo di conservazione del posto".  Art. 93 (impiegati): "l'intera
retribuzione di fatto per i primi sei mesi e al 70% per il periodo
eccedente il 6° mese".  Art. 52 (renewal of 2023): 13 months, 18 for "gravi
patologie invalidanti", "nell'arco di 30 mesi".
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

pytestmark = pytest.mark.census("occhiali-occhialeria-industria")

_START = date(2026, 1, 1)
_HALF = Decimal("0.50")
_SEVENTY = Decimal("0.70")


def _rules(category: WorkerCategory | None = None) -> SicknessRules:
    work = load_ccnl("occhiali-occhialeria-industria").work_rules
    assert work is not None
    rules = (
        work.sickness_rules
        if category is None
        else work.sickness_rules_by_category[category]
    )
    assert rules is not None
    return rules


def _day(
    rules: SicknessRules, number: int, *, serious: bool = False
) -> tuple[Decimal, Decimal, bool]:
    episode = SicknessEpisode(
        "a", _START, _START + timedelta(days=700), serious_illness=serious
    )
    pay = SickPayRules(load_sick_pay_rates(), True, rules)
    day = pay.treatment(episode, SicknessHistory((episode,)))(
        number, _START + timedelta(days=number - 1)
    )
    return day.carenza_rate, day.rate, day.beyond_comporto


@pytest.mark.parametrize(
    ("number", "expected"),
    [
        (1, (_HALF, Decimal(1), False)),
        (180, (_HALF, Decimal(1), False)),
        (181, (_HALF, _SEVENTY, False)),
        (395, (_HALF, _SEVENTY, False)),
        (396, (_HALF, _SEVENTY, True)),
    ],
    ids=["day-1", "day-180", "day-181", "day-395", "day-396"],
)
def test_operai(number: int, expected: tuple[Decimal, Decimal, bool]) -> None:
    """Carenza at 50%, the net pay to day 180, 70% to the comporto."""
    rules = _rules()
    assert rules.net_basis
    assert rules.day_bands[0].gross_basis
    assert _day(rules, number) == expected


@pytest.mark.parametrize(
    ("number", "beyond"),
    [(548, False), (549, True)],
    ids=["day-548", "day-549"],
)
def test_eighteen_months_for_a_serious_illness(number: int, *, beyond: bool) -> None:
    """A serious disabling illness keeps the job for 18 months."""
    assert _day(_rules(), number, serious=True)[2] is beyond


@pytest.mark.parametrize(
    ("number", "expected"),
    [
        (1, (Decimal(1), Decimal(1))),
        (183, (Decimal(1), Decimal(1))),
        (184, (Decimal(1), _SEVENTY)),
    ],
    ids=["day-1", "day-183", "day-184"],
)
def test_impiegati_six_months(number: int, expected: tuple[Decimal, Decimal]) -> None:
    """The whole pay for six months, the carenza included, then 70%."""
    assert _day(_rules(WorkerCategory.IMPIEGATO), number)[:2] == expected


def test_the_comporto_of_several_illnesses_over_thirty_months() -> None:
    """13 and 18 months in 30, hospital stays left out."""
    window = _rules().comporto_windows[0]
    assert (
        window.window_months,
        window.comporto_days,
        window.serious_comporto_days,
        window.hospital_excluded,
    ) == (30, 395, 548, True)


def test_quadri_and_apprentices() -> None:
    """Quadri take the impiegati rules, apprentices those of the operai."""
    work = load_ccnl("occhiali-occhialeria-industria").work_rules
    assert work is not None
    by_category = work.sickness_rules_by_category
    assert by_category[WorkerCategory.QUADRO] == by_category[WorkerCategory.IMPIEGATO]
    assert work.apprentice_sickness_rules == work.sickness_rules
