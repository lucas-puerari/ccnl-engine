"""Lavanderie industriali artt. 45, 84, 112 and 122 (CCNL of 28 March 2023).

Art. 112 (operai): "a) dal 1° al 3° giorno di malattia, il 50% [...] b) dal
4° al 180° giorno di malattia, il 100%"; then "una indennità pari al 50%
[...] per i periodi di malattia eccedenti il 6° mese compiuto e fino al
termine del periodo di conservazione del posto [...] ed una indennità pari
al 100% ai lavoratori affetti da gravi patologie oncologiche".  Art. 122
(impiegati): "l'intera retribuzione di fatto, per i primi 4 mesi di ogni
malattia [...] metà retribuzione di fatto, per i successivi mesi".  Art. 84:
395 days "nell'arco di 30 mesi", 455 for a serious oncological illness, in
"912 giorni di calendario immediatamente precedenti".  Art. 45: the
apprentice operaio and impiegato take the treatment of art. 112.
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

pytestmark = pytest.mark.census("lavanderie-industriali-assosistema")

_START = date(2026, 1, 1)
_HALF = Decimal("0.50")


def _rules(category: WorkerCategory | None = None) -> SicknessRules:
    work = load_ccnl("lavanderie-industriali-assosistema").work_rules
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
        "a", _START, _START + timedelta(days=600), serious_illness=serious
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
        (181, (_HALF, _HALF, False)),
        (395, (_HALF, _HALF, False)),
        (396, (_HALF, _HALF, True)),
    ],
    ids=["day-1", "day-180", "day-181", "day-395", "day-396"],
)
def test_operai(number: int, expected: tuple[Decimal, Decimal, bool]) -> None:
    """Carenza at 50%, 100% to day 180, 50% to the comporto of 395 days."""
    assert _day(_rules(), number) == expected


@pytest.mark.parametrize(
    ("number", "expected"),
    [(181, (Decimal(1), False)), (455, (Decimal(1), False)), (456, (Decimal(1), True))],
    ids=["day-181", "day-455", "day-456"],
)
def test_operai_serious_oncological_illness(
    number: int, expected: tuple[Decimal, bool]
) -> None:
    """100% past the sixth month, comporto of 455 days."""
    assert _day(_rules(), number, serious=True)[1:] == expected


@pytest.mark.parametrize(
    ("number", "expected"),
    [
        (1, (Decimal(1), Decimal(1))),
        (122, (Decimal(1), Decimal(1))),
        (123, (Decimal(1), _HALF)),
    ],
    ids=["day-1", "day-122", "day-123"],
)
def test_impiegati_four_months_of_each_illness(
    number: int, expected: tuple[Decimal, Decimal]
) -> None:
    """The whole pay for four months, the carenza included, then half."""
    assert _day(_rules(WorkerCategory.IMPIEGATO), number)[:2] == expected


def test_quadri_and_apprentices() -> None:
    """Quadri take the impiegati rules, apprentices those of the operai."""
    work = load_ccnl("lavanderie-industriali-assosistema").work_rules
    assert work is not None
    by_category = work.sickness_rules_by_category
    assert by_category[WorkerCategory.QUADRO] == by_category[WorkerCategory.IMPIEGATO]
    assert work.apprentice_sickness_rules == work.sickness_rules
