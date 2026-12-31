"""Tessile-abbigliamento-moda art. 62 B and D (renewal of 11 November 2024).

From 1 January 2025, PDF pp. 18-20: "dal 1° al 3° giorno di malattia: 100%
[...] per tutti gli eventi di malattia con prognosi superiore a 5 giorni";
for the short ones "100% [...] per il primo evento nell'anno [...] 66% [...]
per il secondo ed il terzo evento nell'anno [...] 50% [...] dal quarto
evento nell'anno".  "operai: 100% della retribuzione netta normale fino al
180° giorno di malattia [...] una indennità pari al 50% [...] per i periodi
di malattia eccedenti il 6° mese compiuto e fino al termine del periodo di
conservazione del posto"; "Intermedi e impiegati: corresponsione
dell'intera retribuzione per i primi 4 mesi di ogni malattia e [...] di
metà retribuzione per i successivi mesi"; comporto "di 13 mesi è pari a 394
giorni di calendario", 456 for a certified disability, over 909 days.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.comporto.models import ComportoWindow
from italian_payroll_engine.sickness.day.episode_extension.rules import (
    serious_limit,
    serious_window,
)
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

pytestmark = pytest.mark.census("tessile-smi")

_START = date(2026, 1, 1)
_HALF = Decimal("0.50")


def _rules(category: WorkerCategory | None = None) -> SicknessRules:
    work = load_ccnl("tessile-smi").work_rules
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


def _day(
    rules: SicknessRules,
    number: int,
    episode: SicknessEpisode,
    earlier: tuple[SicknessEpisode, ...] = (),
) -> tuple[Decimal, Decimal, bool]:
    pay = SickPayRules(load_sick_pay_rates(), True, rules)
    day = pay.treatment(episode, SicknessHistory((*earlier, episode)))(
        number, episode.started_on + timedelta(days=number - 1)
    )
    return day.carenza_rate, day.rate, day.beyond_comporto


def _short(rank: int) -> SicknessEpisode:
    first = 1 + 20 * rank
    return SicknessEpisode(
        f"s{rank}", _on(first), _on(first + 2), short_absence_exempt=False
    )


@pytest.mark.parametrize(
    ("rank", "rate"),
    [(0, Decimal(1)), (1, Decimal("0.66")), (2, Decimal("0.66")), (3, _HALF)],
    ids=["first", "second", "third", "fourth"],
)
def test_the_carenza_of_short_events_by_rank(rank: int, rate: Decimal) -> None:
    """Three-day events of 2026: 100%, 66%, 66%, then 50%."""
    earlier = tuple(_short(n) for n in range(rank))

    assert _day(_rules(), 1, _short(rank), earlier)[0] == rate


def test_an_illness_of_more_than_five_days_pays_the_carenza_in_full() -> None:
    """Four short events, then ten days: the carenza at 100%."""
    earlier = tuple(_short(n) for n in range(4))
    longer = SicknessEpisode("long", _on(101), _on(110))

    assert _day(_rules(), 1, longer, earlier)[0] == Decimal(1)


@pytest.mark.parametrize(
    ("number", "expected"),
    [
        (180, (Decimal(1), False)),
        (181, (_HALF, False)),
        (394, (_HALF, False)),
        (395, (_HALF, True)),
    ],
    ids=["day-180", "day-181", "day-394", "day-395"],
)
def test_operai_net_pay_to_day_180_then_half(
    number: int, expected: tuple[Decimal, bool]
) -> None:
    """The net pay to day 180, 50% to the comporto of 394 days."""
    rules = _rules()
    assert rules.net_basis
    assert _day(rules, number, SicknessEpisode("a", _START, _on(500)))[1:] == expected


@pytest.mark.parametrize(
    ("number", "rate"),
    [(122, Decimal(1)), (123, _HALF)],
    ids=["day-122", "day-123"],
)
def test_impiegati_four_months_of_each_illness(number: int, rate: Decimal) -> None:
    """Four months in full (122 days), then half."""
    rules = _rules(WorkerCategory.IMPIEGATO)
    assert _day(rules, number, SicknessEpisode("a", _START, _on(500)))[1] == rate


@pytest.mark.parametrize("block", range(10))
@pytest.mark.parametrize(
    ("serious", "number", "beyond"),
    [(False, 394, False), (False, 395, True), (True, 456, False), (True, 457, True)],
)
def test_serious_illness_comporto_in_every_block(
    block: int, serious: bool, number: int, beyond: bool
) -> None:
    """Check both sides of the serious and ordinary limits.

    At level 3: EUR 1,853.17 / 26 x 50% = EUR 35.64 through
    day 456 of a certified serious illness, then EUR 0 employer integration;
    without it, EUR 35.64 through day 394, then EUR 0.
    """
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    retail = work.subsector_rules["retail_distribution"]
    blocks = (
        work.sickness_rules,
        *work.sickness_rules_by_category.values(),
        *work.sickness_rules_by_role.values(),
        retail.sickness_rules,
        *retail.sickness_rules_by_category.values(),
    )
    rules = blocks[block]
    assert rules is not None
    episode = SicknessEpisode("a", _START, _on(500), serious_illness=serious)
    if block >= 7 and not serious:
        number = 183 if not beyond else 184
    assert _day(rules, number, episode)[2] is beyond


def test_optional_serious_extension_requires_both_window_and_diagnosis() -> None:
    """No extension without a clause or diagnosis; 394 stays 394.

    At level 3, 394 days at 50% pay EUR 35.64 on their last day;
    an eligible 456th day pays EUR 35.64, the 457th pays EUR 0.
    """
    window = ComportoWindow(
        seniority_months_from=0, window_months=30, comporto_days=394
    )
    assert serious_window(None, True, 456) is None
    assert serious_window(window, False, 456) is window
    assert serious_window(window, True, None) is window
    extended = serious_window(window, True, 456)
    assert extended is not None
    assert extended.comporto_days == 456
    assert serious_limit(394, False, 456) == 394
    assert serious_limit(394, True, None) == 394
    assert serious_limit(394, True, 456) == 456
    assert serious_limit(500, True, 456) == 500


def test_the_comporto_over_909_days_and_with_a_disability() -> None:
    """394 days in 909; 456 for a disability certified under L. 68/1999."""
    rules = _rules()
    assert (rules.comporto_windows[0].window_days, rules.disabled_comporto_days) == (
        909,
        456,
    )
    earlier = SicknessEpisode("a", _START, _on(300))
    later = SicknessEpisode("b", _on(401), _on(600))
    assert not _day(rules, 94, later, (earlier,))[2]
    assert _day(rules, 95, later, (earlier,))[2]
