"""ASSIV Art. 124 (2013, p. 82): "normale retribuzione netta mensile", 180 days.

The indemnity of INPS carries no contributions: grossed up by the worker's rate
of 9.75667%, it replaces the same share of the pay. Levels 1 to 3 keep the net of
the month worked, within a cent of rounding.

Level 4 earns 1,418.88 + 2 x 21.13 = 1,461.14, below the daily minimum of INPS:
worked, 26 x 58.13 = 1,511 bear contributions; ill, the top-up of the employer has
no minimum to respect (INPS circ. 6/2026, par. 1). DECLARED READING: the normal
net is measured with the contributions of the ill month, 3.94 more than worked.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import OPERAIO, run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("level", "worked", "ill"),
    [
        ("1", "1636.12", "1636.11"),
        ("2", "1558.82", "1558.81"),
        ("3", "1439.51", "1439.51"),
        ("4", "1309.62", "1313.56"),
    ],
)
def test_the_sickness_keeps_the_normal_net(level: str, worked: str, ill: str) -> None:
    """From 2 to 13 March 2026, against the same month worked."""
    sick = SicknessEpisode("march", date(2026, 3, 2), date(2026, 3, 13))

    nets = [
        run(
            3,
            *events,
            ccnl="vigilanza-privata-assiv",
            level=level,
            category=OPERAIO,
            hired=date(2020, 1, 1),
        ).period_net
        for events in ((), (sick,))
    ]

    assert nets == [Decimal(worked), Decimal(ill)]
