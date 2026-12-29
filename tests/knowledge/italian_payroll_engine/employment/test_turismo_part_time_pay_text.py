"""Turismo part time: art. 69 c. 1 and art. 76 c. 1, 2010 scan pp. 98-99.

Art. 76 c. 1: "Le maggiorazioni previste dai precedenti articoli 74 e 75 non
rientrano nella retribuzione ed escludono il computo del compenso [...] su
ogni altro istituto".  Level 4, twenty hours of forty in March 2026:

- the month is half: 1,660.69 / 2 = 830.35 (small hotels 826.99);
- ten hours moved by the flexible clause: 1.5% of 10 x 1,660.69 / 172 =
  1.45 (1.44); ten added by the elastic one: x 1.315 = 126.97 (126.45);
- the TFR is the ordinary pay over 13.5, less the 0.50% of L. 297/1982 on
  the pay subject to contributions, premiums included: 830.35 / 13.5 -
  0.005 x 830.35 = 57.36; with 126.97 more, 61.51 - 0.005 x 957.32 = 56.72:
  the premium adds nothing (small hotels 57.12, 56.49).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.turismo_cases import (
    MAIN,
    SMALL,
    amount,
    run,
)

_HALF = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}
_MOVED, _ADDED = OvertimeKind.ELASTIC_PLACEMENT, OvertimeKind.ELASTIC_INCREASE


@pytest.mark.parametrize(
    ("ccnl", "month", "tfr"),
    [(MAIN, "830.35", "57.36"), (SMALL, "826.99", "57.12")],
    ids=[MAIN, SMALL],
)
def test_the_pay_is_in_proportion_to_the_hours(ccnl: str, month: str, tfr: str) -> None:
    """Half the hours, half the month and its TFR."""
    result = run("regular", 3, ccnl=ccnl, employment=_HALF)

    assert result.period_gross == Decimal(month)
    assert amount(result, "tfr_2026-03-regular") == Decimal(tfr)


@pytest.mark.parametrize(
    ("ccnl", "clause", "premium", "tfr"),
    [
        (MAIN, _MOVED, "1.45", "57.35"),
        (MAIN, _ADDED, "126.97", "56.72"),
        (SMALL, _MOVED, "1.44", "57.12"),
        (SMALL, _ADDED, "126.45", "56.49"),
    ],
    ids=[f"{c}-{k}" for c in (MAIN, SMALL) for k in ("moved", "added")],
)
def test_the_clause_premiums_are_out_of_the_tfr(
    ccnl: str, clause: OvertimeKind, premium: str, tfr: str
) -> None:
    """The premium is paid and adds nothing to the base of the TFR."""
    hours = OvertimeEvent(date(2026, 3, 10), Decimal(10), kind=clause)
    result = run("regular", 3, ccnl=ccnl, events=(hours,), employment=_HALF)

    assert amount(result, "_evt0") == Decimal(premium)
    assert amount(result, "tfr_2026-03-regular") == Decimal(tfr)
