"""Gas-acqua art. 32 (CCNL of 8 May 2025, integral text, PDF pp. 112-114).

"conservazione del posto per 12 mesi continuativi. Si considera
prosecuzione del periodo continuativo di 12 mesi la malattia [...] che
intervenga non oltre 30 giorni dalla cessazione della malattia [...]
precedente"; "il limite massimo di 18 mesi di assenza, durante l'arco
temporale massimo dei 36 mesi consecutivi"; for "malattie di particolare
gravità" the 12 months become 18 and the 18 become 24; "Durante il periodo
di conservazione del posto [...] l'azienda corrisponde al lavoratore la
retribuzione globale".  Months at 365/12: 365, 548 and 730 days.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("gas-acqua-utilitalia")

_START = date(2026, 1, 1)


def _on(n: int) -> date:
    return _START + timedelta(days=n - 1)


def _day(
    number: int, episode: SicknessEpisode, earlier: tuple[SicknessEpisode, ...] = ()
) -> tuple[Decimal, bool]:
    work = load_ccnl("gas-acqua-utilitalia").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    pay = SickPayRules(load_sick_pay_rates(), True, work.sickness_rules)
    day = pay.treatment(episode, SicknessHistory((*earlier, episode)))(
        number, episode.started_on + timedelta(days=number - 1)
    )
    return day.rate, day.beyond_comporto


@pytest.mark.parametrize(
    ("number", "beyond"),
    [(181, False), (365, False), (366, True)],
    ids=["day-181", "day-365", "day-366"],
)
def test_one_illness_keeps_the_whole_pay_for_12_months(
    number: int, *, beyond: bool
) -> None:
    """The whole pay to day 365 of one illness, past the comporto from 366."""
    assert _day(number, SicknessEpisode("a", _START, _on(800))) == (
        Decimal(1),
        beyond,
    )


@pytest.mark.parametrize(
    ("number", "beyond"),
    [(548, False), (549, True)],
    ids=["day-548", "day-549"],
)
def test_a_serious_illness_reaches_18_months(number: int, *, beyond: bool) -> None:
    """A serious illness: 18 months of one illness, 548 days."""
    episode = SicknessEpisode("a", _START, _on(800), serious_illness=True)

    assert _day(number, episode)[1] is beyond


@pytest.mark.parametrize(
    ("number", "beyond"),
    [(248, False), (249, True)],
    ids=["day-248", "day-249"],
)
def test_18_months_over_several_illnesses_in_36(number: int, *, beyond: bool) -> None:
    """300 sick days, 100 of work, then 248 more reach the 548 of the window."""
    earlier = SicknessEpisode("a", _START, _on(300))
    later = SicknessEpisode("b", _on(401), _on(800))

    assert _day(number, later, (earlier,))[1] is beyond
