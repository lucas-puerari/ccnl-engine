"""The injury of a florovivaista on the contractual wage of 1 February.

Area 2: 8.09 x 169 = 1,367.21 a month, with three increments 1,401.29, 53.90 a day;
from 1 June 2026 8.50259 x 169 = 1,436.94.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.reference.rules import (
    WAGE_UNKNOWN,
)
from italian_payroll_engine.events import WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    FLOWERS,
    PART_TIME,
    agri_run,
    otd_run,
    posted,
    provincial,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

D = Decimal
_EVENT = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 31))


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_the_injury_of_a_member_of_a_cassa() -> None:
    """The three days of the law alone, and no day of the year to state."""
    member = {"extra_legem_fund_member": True}
    for run in (
        agri_run(_EVENT, sector=FLOWERS, firm=member),
        otd_run("20", _EVENT, sector=FLOWERS, firm=member),
    ):
        found = posted(run)
        assert "evt0_crnz" in found
        assert "evt0_intg" not in found
        assert not [i for i in run.issues if i.fact == "top_up_days_in_year"]


def _top_up(result: PeriodResult) -> tuple[Decimal, list[str]]:
    codes = [i.code for i in result.issues if i.code == WAGE_UNKNOWN]
    return posted(result)["evt0_intg"], codes


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_the_top_up_of_the_month() -> None:
    """March, June after the rise, part time and a contratto provinciale.

    March: 53.90 x 22 = 1,185.80 less the 980.90 of INAIL.  June keeps the wage of
    February, 21 days, though the month is paid with the new table.
    """
    june = WorkInjuryEvent(date(2026, 6, 2), date(2026, 6, 30))
    since = provincial("100", date(2026, 6, 1))
    runs = [
        agri_run(_EVENT, sector=FLOWERS),
        agri_run(june, sector=FLOWERS, month=6),
        agri_run(_EVENT, sector=FLOWERS, **PART_TIME),
        agri_run(_EVENT, sector=FLOWERS, element=provincial("100")),
        agri_run(june, sector=FLOWERS, month=6, element=since),
    ]
    assert [_top_up(r) for r in runs] == [
        (D("204.90"), []),
        (D("141.80"), []),
        (D("126.11"), []),
        (D("219.39"), []),
        (D("211.41"), [WAGE_UNKNOWN]),
    ]
