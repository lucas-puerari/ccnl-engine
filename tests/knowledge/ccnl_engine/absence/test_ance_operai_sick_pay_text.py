"""Edilizia ANCE operai: the pay of an illness and of an injury at work.

Testo coordinato signed on 24 March 2026 (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF pages.
The hour is minimo, ex contingenza and indennità territoriale: 11.397225 at
level 3 over 173, 8.275721 at the row b) over 208 (March 2026).

Art. 26 (pp. 31-32), ill from Monday 2 to Wednesday 11 March 2026, ten days, six
days a week.  A sixth of the week is 6.666667 hours at level 3, 75.9815 a day;
8 hours at the row b), whose week is of 48 (art. 6, p. 12), 66.2058 a day.

- days 1 to 3, an illness over 6 days: 0.5495 x 3 = 1.6485: 125.26 and 109.14;
- days 4 to 10, INPS days but Sunday 8: 0.3795 x 6 = 2.277: 173.01 and 150.75;
- eight hours of unjustified absence in February take off 8/173, 119.46 and
  165.01, or 8/208 for the discontinui, 104.94 and 144.95.

Art. 27 (pp. 32-33), injured on Monday 9 March, unable until the 29th: twenty
calendar days at 0.2538, a seventh of the week each: 11.397225 x 40 / 7 x
5.076 = 330.58, 8.275721 x 48 / 7 x 5.076 = 288.05.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import SicknessEpisode, WorkInjuryEvent
from ccnl_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.ccnl_engine.compensation.building_payslips import building_payslip

pytestmark = pytest.mark.census("edilizia-ance")


def _paid(level: str, event: SicknessEpisode | WorkInjuryEvent) -> dict[str, Decimal]:
    result = building_payslip(
        f"edilizia-ance {level} operaio", hours=100, events=(event,)
    )
    return {i.item_id.split("_evt0_")[-1]: i.amount for i in result.pay_items}


@pytest.mark.parametrize(
    ("level", "absent", "waiting", "later"),
    [
        ("3", None, "125.26", "173.01"),
        ("D1", None, "109.14", "150.75"),
        ("3", 8, "119.46", "165.01"),
        ("D1", 8, "104.94", "144.95"),
    ],
    ids=["level_3", "row_b", "level_3_absent", "row_b_absent"],
)
def test_the_illness(level: str, absent: int | None, waiting: str, later: str) -> None:
    """Art. 26: the coefficients on a sixth of the week, less the absence."""
    paid = _paid(
        level,
        SicknessEpisode(
            episode_id="e1",
            started_on=date(2026, 3, 2),
            ended_on=date(2026, 3, 11),
            inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
            unjustified_absence_hours_before=(
                None if absent is None else Decimal(absent)
            ),
        ),
    )
    assert (paid["crnz"], paid["intg"]) == (Decimal(waiting), Decimal(later))


@pytest.mark.parametrize(
    ("level", "pay"), [("3", "330.58"), ("D1", "288.05")], ids=["level_3", "row_b"]
)
def test_the_injury(level: str, pay: str) -> None:
    """Art. 27: 0.2538 of a seventh of the week, each calendar day."""
    event = WorkInjuryEvent(
        injury_on=date(2026, 3, 9),
        ended_on=date(2026, 3, 29),
        inail_ferie_pay=Decimal(0),
    )
    assert _paid(level, event)["intg"] == Decimal(pay)
