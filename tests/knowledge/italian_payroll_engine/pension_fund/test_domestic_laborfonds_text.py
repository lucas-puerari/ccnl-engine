"""Laborfonds for the domestic workers of Trentino-Alto Adige.

CCNL lavoro domestico of 28 October 2025, art. 52 c. 2 (PDF p. 53): "il
contributo a carico del datore di lavoro sia pari allo 1 per cento della
retribuzione utile per il calcolo del trattamento di fine rapporto e il
contributo a carico del lavoratore sia pari allo 0,55 per cento".  The note
Laborfonds filed with COVIP on 30 October 2026 has the same rates for this
CCNL (p. 71), from the month after the enrolment, and 5.16 EUR at the first
contribution, half each.  Solidarity: 10% of the employer part (D.Lgs.
252/2005 art. 16 c. 1).

A worker who joins on 10 March 2026, TFR pay with board and lodging:

- convivente CS, 1193.84 + 199.80 = 1393.64: 13.94, 7.67, 1.39;
- orario ridotto BS, 737.39 + 199.80 = 937.19: 9.37, 5.15, 0.94;
- non convivente CS, 1438.67: 14.39, 7.91, 1.44.

April adds 2.58 to each part: 16.52, 10.25 and 1.65 for the first one.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import PensionFundEnrolment
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month
from tests.knowledge.italian_payroll_engine.pension_fund.builders import posted, shares

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_HOURLY = "lavoro-domestico-non-convivente"
_MEMBER = PensionFundEnrolment(
    "LABORFONDS",
    Decimal("0.0055"),
    tfr_to_fund=True,
    enrolled_on=date(2026, 3, 10),
)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "first", "later"),
    [
        (_LIVE_IN, "CS", ("16.52", "10.25", "1.65"), ("13.94", "7.67", "1.39")),
        (_REDUCED, "BS", ("11.95", "7.73", "1.20"), ("9.37", "5.15", "0.94")),
        (_HOURLY, "CS", ("16.97", "10.49", "1.70"), ("14.39", "7.91", "1.44")),
    ],
    ids=[_LIVE_IN, _REDUCED, _HOURLY],
)
def test_a_member_of_laborfonds(
    ccnl_id: str, level: str, first: tuple[str, ...], later: tuple[str, ...]
) -> None:
    """The fee falls in April, the month of the first contribution."""
    april = domestic_month(ccnl_id, level, 4, pension_fund=_MEMBER)
    may = domestic_month(ccnl_id, level, 5, pension_fund=_MEMBER)

    assert posted(april) == shares(*first)
    assert posted(may) == shares(*later)
