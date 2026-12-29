"""Logistica, cooperative section art. 63 B, the injury of a member (p. 101).

Read on the page image: the employer advances the INAIL indemnity and reaches,
"compresa la carenza", 100% of the pay of points 1, 2, 3, 4 and 6 of art. 61
on the first day after the injury, 90% from the second to the fourth, 100%
from the fifth.

Injured on Monday 9 March 2026, back on the 21st; a day is 1/22 of the month:

- level 3, minimum 1,916.84 / 22 = 87.13: waiting days 87.13 x (1 + 0.90 +
  0.90) = 243.96; INAIL 1,946.84 / 168 x 39 / 6 = 75.32, with the twelfths of
  the 13th and 14th x 14 / 12 = 87.88, at 60% 52.73 for the eight days from the
  13th to the 20th = 421.82; Friday the 13th, the fourth day, at 90% and the
  five working days after it whole, 87.13 x 5.9 = 514.07, less 421.82 = 92.25;
- level C3, 1,971.61 / 22 = 89.62: 250.94; INAIL on 2,021.61, 438.02; 89.62 x
  5.9 = 528.74, less 438.02 = 90.72.

No clause of these pages keeps those twelfths apart, as cc. 8 and 9 of art. 63 B
do: the whole indemnity is set against the top-up.

Past the 90th day (c. 6), injured on 9 January 2026, INAIL at 75%: in May 87.88
x 75% x 31 = 2,043.17, above the 1,916.84 of the month, stays with the member
whole and there is no top-up; level C3, 91.25 x 75% x 31 = 2,121.64.  April is
compared as one month: 87.88 x (60% x 9 + 75% x 21) = 1,858.62, top-up 1,916.84
- 1,858.62 = 58.22.

The cents follow the days deducted, each rounded by element.
An employee who is no member has art. 63 B whole, on the whole monthly pay:
265.48, 361.56 and 169.39 at level 3, the twelfths kept apart.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_INJURY = WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 20))
_LONG = WorkInjuryEvent(date(2026, 1, 9), date(2026, 12, 31))


def _items(
    ccnl_id: str, level: str, subsector: str | None, event: WorkInjuryEvent, month: int
) -> dict[str, Decimal]:
    """Run a month of the injury of an operaio.

    Returns:
        The amounts paid for the injury, by the last part of their item.
    """
    result = commercio_run(
        event,
        month=month,
        ccnl_id=ccnl_id,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
        employer=EmployerProfile(
            headcount=Headcount(20),
            legacy_section_applicable=False,
            subsector=subsector,
        ),
    )
    return {i.item_id.rsplit("_", 1)[1]: i.amount for i in result.pay_items}


def _paid(ccnl_id: str, level: str, subsector: str | None) -> tuple[Decimal, ...]:
    """Run March 2026 for an operaio injured on the 9th.

    Returns:
        The waiting days, the INAIL indemnity advanced and the top-up.
    """
    items = _items(ccnl_id, level, subsector, _INJURY, 3)
    return items["crnz"], items["inail"], items["intg"]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_injury_of_an_operaio() -> None:
    """Level 3, a member and an employee who is none."""
    ccnl = "logistica-trasporto-confetra"
    assert _paid(ccnl, "3", "cooperazione_soci") == (
        Decimal("243.96"),
        Decimal("421.82"),
        Decimal("92.25"),
    )
    assert _paid(ccnl, "3", None) == (
        Decimal("265.48"),
        Decimal("361.56"),
        Decimal("169.39"),
    )


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_injury_of_a_driver() -> None:
    """Level C3, a member."""
    ccnl = "logistica-trasporto-confetra-viaggiante"
    assert _paid(ccnl, "C3", "cooperazione_soci") == (
        Decimal("250.94"),
        Decimal("438.02"),
        Decimal("90.72"),
    )


@pytest.mark.parametrize(
    ("ccnl_id", "level", "indemnity"),
    [
        ("logistica-trasporto-confetra", "3", "2043.17"),
        ("logistica-trasporto-confetra-viaggiante", "C3", "2121.64"),
    ],
)
def test_a_member_keeps_the_whole_indemnity_above_the_pay(
    ccnl_id: str, level: str, indemnity: str
) -> None:
    """May 2026, c. 6: INAIL alone, nothing withheld and no part beside it."""
    items = _items(ccnl_id, level, "cooperazione_soci", _LONG, 5)
    assert items["inail"] == Decimal(indemnity)
    assert not {"intg", "ratei", "ferie"} & items.keys()


@pytest.mark.parametrize(
    ("ccnl_id", "level", "indemnity", "top_up"),
    [
        ("logistica-trasporto-confetra", "3", "1858.62", "58.22"),
        ("logistica-trasporto-confetra-viaggiante", "C3", "1930.01", "41.60"),
    ],
)
def test_the_month_inail_passes_to_the_higher_rate_is_compared_whole(
    ccnl_id: str, level: str, indemnity: str, top_up: str
) -> None:
    """April 2026: nine days at 60% and 21 at 75% against one month of pay."""
    items = _items(ccnl_id, level, "cooperazione_soci", _LONG, 4)
    assert (items["inail"], items["intg"]) == (Decimal(indemnity), Decimal(top_up))
