"""The TFR of the building operai in the days away: art. 2120 c. 3 c.c.

"In caso di sospensione della prestazione di lavoro nel corso dell'anno per una
delle cause di cui all'articolo 2110, [...] deve essere computato nella
retribuzione di cui al primo comma l'equivalente della retribuzione a cui il
lavoratore avrebbe avuto diritto in caso di normale svolgimento del rapporto di
lavoro."  Level 3 of March 2026, 22 working days of eight hours: the hour is
minimo and contingenza over 173 with the 4.95% and the 18.5% (23.45%), and the
EDR is on none of the lists.  PMI: (1,414.38 + 520.00) / 173 x 1.2345 = 13.8034,
2,429.40 on 176 hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    MaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census(
    "edilizia-ance",
    "edilizia-artigianato-cna",
    "edilizia-cooperative-ancpl",
    "edilizia-pmi-confapi-aniem",
)

_LEAVE = MaternityLeaveEvent(date(2026, 2, 1), date(2026, 6, 30))
_PMI = "edilizia-pmi-confapi-aniem 3 operaio"


def _illness(first: date, last: date) -> SicknessEpisode:
    return SicknessEpisode(
        episode_id="march",
        started_on=first,
        ended_on=last,
        inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
    )


def _base(
    who: str, event: WorkEvent | None, hours: int = 0, weekly: int | None = None
) -> Decimal:
    """Return the TFR base of March 2026.

    Returns:
        The base the quota is computed on.
    """
    events = () if event is None else (event,)
    result = building_payslip(who, hours=hours, weekly=weekly, events=events)
    (base,) = [d.inputs["base"] for d in result.decisions if d.capability == "tfr"]
    return Decimal(str(base))


@pytest.mark.parametrize(
    ("ccnl_id", "base"),
    [
        ("edilizia-ance", "2476.30"),
        ("edilizia-artigianato-cna", "2442.20"),
        ("edilizia-cooperative-ancpl", "2467.67"),
        ("edilizia-pmi-confapi-aniem", "2429.40"),
    ],
    ids=[
        "edilizia-ance",
        "edilizia-artigianato-cna",
        "edilizia-cooperative-ancpl",
        "edilizia-pmi-confapi-aniem",
    ],
)
def test_a_whole_month_on_leave(ccnl_id: str, base: str) -> None:
    """The base of the 176 hours not worked, no hour paid."""
    assert _base(f"{ccnl_id} 3 operaio", _LEAVE) == Decimal(base)


@pytest.mark.parametrize(
    "event",
    [
        _illness(date(2026, 2, 20), date(2026, 4, 10)),
        WorkInjuryEvent(
            injury_on=date(2026, 2, 9),
            ended_on=date(2026, 4, 29),
            inail_ferie_pay=Decimal(0),
        ),
        _LEAVE,
    ],
    ids=["illness", "injury", "maternity"],
)
def test_every_cause_has_the_same_base(event: WorkEvent) -> None:
    """The percentages accrued in the days are not counted twice."""
    assert _base(_PMI, event) == Decimal("2429.40")


def test_part_of_the_month_adds_to_the_hours_worked() -> None:
    """Ill from the 16th to the 31st: 80 hours worked and 96 away."""
    ill = _illness(date(2026, 3, 16), date(2026, 3, 31))
    worked = _base(_PMI, None, 80)
    assert _base(_PMI, ill, 80) - worked == Decimal("1325.13")


def test_a_half_time_has_the_hours_of_the_contract() -> None:
    """Twenty hours a week: half of the 176."""
    assert _base(_PMI, _LEAVE, weekly=20) == Decimal("1214.70")
