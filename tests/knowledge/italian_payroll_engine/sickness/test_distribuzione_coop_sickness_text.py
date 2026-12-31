"""Distribuzione cooperativa artt. 162 and 164 (2011 text, PDF pp. 182-184).

Art. 164 c. 5: "Ferma restando la corresponsione della normale retribuzione
per i primi tre giorni di malattia (periodo di carenza)"; c. 3: the INPS
days topped up "fino al raggiungimento del normale trattamento economico
complessivo"; art. 162 c. 1: "il periodo eccedente i 180 giorni, per anno
solare, sia considerato di aspettativa senza retribuzione".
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

pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")

_START = date(2026, 1, 1)


def _day(
    number: int, episode: SicknessEpisode, earlier: tuple[SicknessEpisode, ...] = ()
) -> tuple[Decimal, Decimal, bool]:
    work = load_ccnl("distribuzione-cooperativa-ancc").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    pay = SickPayRules(load_sick_pay_rates(), True, work.sickness_rules)
    day = pay.treatment(episode, SicknessHistory((*earlier, episode)))(
        number, episode.started_on + timedelta(days=number - 1)
    )
    return day.carenza_rate, day.rate, day.beyond_comporto


def test_the_carenza_at_the_normal_pay() -> None:
    """The first three days at the whole pay, as the INPS days."""
    episode = SicknessEpisode("a", _START, _START + timedelta(days=4))

    assert _day(1, episode) == (Decimal(1), Decimal(1), False)


@pytest.mark.parametrize(
    ("number", "beyond"),
    [(80, False), (81, True)],
    ids=["day-180-of-the-year", "day-181-of-the-year"],
)
def test_180_days_in_the_calendar_year(number: int, *, beyond: bool) -> None:
    """100 sick days in January-April, then 80 more: day 181 of 2026 is unpaid."""
    earlier = SicknessEpisode("a", _START, _START + timedelta(days=99))
    later = SicknessEpisode("b", date(2026, 6, 1), date(2026, 9, 30))

    assert _day(number, later, (earlier,))[2] is beyond
