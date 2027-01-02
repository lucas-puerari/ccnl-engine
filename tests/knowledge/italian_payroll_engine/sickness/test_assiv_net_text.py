"""ASSIV Art. 124 (2013, p. 82): ordinary monthly net pay for up to 180 days.

Level 4, March 2026: 1,418.88 + 2 x 21.13 = 1,461.14. Fully worked,
26 x 58.13 = 1,511.38, rounded to 1,511 for INPS (circ. 6/2026, §1).
Employee contribution at 9.75667% is 147.42. The payslip net is 1,461.14
- 147.42 - 65.74 IRPEF - 1.42 fund contribution + 63.06 tax credit = 1,309.62.

The 11 daily quotas for 2-13 March deduct 618.18: 168.60 in waiting days
and 449.58 in indemnified days. INPS advances 224.79. Net of contributions
alone the target is 1,313.72. Less the advance, the contributory pay has to
leave 1,088.93. On contributory pay of 1,206.69 the withholding is 117.76
(base rounded to 1,207, since the month with the benefit has no minimum).
Thus the company integration is 1,206.69 - (1,461.14 - 618.18 + 168.60)
= 195.13, leaving the same tax base and month net as if worked.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    OPERAIO,
    paid,
    run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_level_four_sickness_preserves_the_worked_net_after_the_inps_minimum() -> None:
    """The worked-month minimum changes the top-up, not the actual INPS base."""
    sick = SicknessEpisode("march", date(2026, 3, 2), date(2026, 3, 13))
    slug = "vigilanza-privata-assiv"
    hire = date(2020, 1, 1)
    worked = run(3, ccnl=slug, level="4", category=OPERAIO, hired=hire)
    absent = run(3, sick, ccnl=slug, level="4", category=OPERAIO, hired=hire)
    assert worked.period_net == Decimal("1309.62")
    assert paid(absent, "_abs") == Decimal("618.18")
    assert paid(absent, "_crnz") == Decimal("168.60")
    assert paid(absent, "_inps") == Decimal("224.79")
    assert paid(absent, "_intg") == Decimal("195.13")
    assert absent.period_net == Decimal("1309.62")


@pytest.mark.parametrize(
    ("level", "worked_net", "sick_net"),
    [
        ("1", "1636.12", "1636.11"),
        ("2", "1558.82", "1558.81"),
        ("3", "1439.51", "1439.51"),
    ],
)
def test_no_change_when_the_worked_wage_is_above_the_floor(
    level: str,
    worked_net: str,
    sick_net: str,
) -> None:
    """Levels 1-3 already preserve normal net within one cent of rounding."""
    sick = SicknessEpisode("march", date(2026, 3, 2), date(2026, 3, 13))
    slug = "vigilanza-privata-assiv"
    hire = date(2020, 1, 1)
    worked = run(3, ccnl=slug, level=level, category=OPERAIO, hired=hire)
    absent = run(3, sick, ccnl=slug, level=level, category=OPERAIO, hired=hire)
    assert worked.period_net == Decimal(worked_net)
    assert absent.period_net == Decimal(sick_net)
