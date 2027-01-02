"""Area Sanità 2022-2024, art. 20: the notice of the employer.

c. 1: 8 months up to 2 years of service, 15 days more for each further year
up to 4 months more, a fraction of a year counting from the half; c. 9 with
2019-2021 art. 59 c. 2 lett. c): the pay of the month, here with the
exclusivity allowance and the rateo of the thirteenth.

Dismissed on 31 March 2026.  Tabellare 3,846.60, specificità 124.19 and
anticipation 38.47 are 4,009.26; exclusivity 166.86 up to 5 years, 565.09
from 5 to 15.

Lett. c) lists monthly items: the rateo of the thirteenth is added by art.
2121 c.c., the declared reading of this agreement, and the advance of the
2025-2027 renewal is counted with the tabellare.

- 14 months of service: 8 months of 4,176.12 x 13/12 = 36,193.04;
- 3 years and 7 months count 4: 9 months of the same, 40,717.17;
- 10 years: the ceiling of 12 months of 4,574.35 x 13/12 = 59,466.55.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("dirigenza-sanitaria-area-sanita-aran")


@pytest.mark.parametrize(
    ("hired", "amount"),
    [
        (date(2025, 1, 1), "36193.04"),
        (date(2022, 9, 1), "40717.17"),
        (date(2016, 1, 1), "59466.55"),
    ],
    ids=["first-band", "half-year-counts", "ceiling"],
)
def test_the_notice_not_given_to_a_manager(hired: date, amount: str) -> None:
    """The months of the band in the pay of art. 59."""
    result = run(
        "regular",
        3,
        ccnl="dirigenza-sanitaria-area-sanita-aran",
        hired=hired,
        ended=date(2026, 3, 31),
        employment={"level_code": "DIRIGENTE"},
        events=(NoticeIndemnityEvent(date(2026, 3, 31)),),
    )
    assert [
        i.amount for i in result.pay_items if i.kind == "notice_indemnity_item"
    ] == [Decimal(amount)]
