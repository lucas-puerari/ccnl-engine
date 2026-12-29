"""Unionchimica art. 46: the top-up of the parental leave, 50% and then 60%.

Renewal of 23 February 2026 (PDF p. 12): "Dal 1°marzo 2026, per il periodo di
congedo parentale di cui all'art. 32 D.lgs. n.151/2001 lett. a) e b),
l'indennità prevista nella misura del 30 % della retribuzione è integrata fino
al [...] 60% della retribuzione stessa per un periodo non superiore a tre mesi
[...], esclusi i periodi in cui è prevista dalla legge un'indennità superiore al
30%".  The renewal of 5 December 2023 (p. 12) has 50% "a far data dal 1° gennaio
2024".

Level D, 2,267.00 a month: the daily pay of INPS is 2,267.00 x 13/12 / 30 =
81.86389.

- Ten days of September 2026: INPS 30%, 245.59; the firm the other 30%, 245.59.
- Ten days of February 2026: the firm 20%, 163.73.
- Thirty days topped up before, a leave from 1 March: 31 days of March and 29 of
  April make the ninety; 29 x 81.86389 x 30% = 712.22.
- The months INPS pays at 80% have no top-up, nor has the leave of the only
  parent, whom the letters a) and b) do not name.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO, paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run,
    ccnl="chimica-affini-pmi-unionchimica",
    level="D",
    hired=date(2025, 1, 1),
    category=IMPIEGATO,
)


def _leave(
    first: date,
    last: date,
    *,
    before: int = 0,
    enhanced: int = 90,
    single: bool = False,
) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        first,
        last,
        date(2025, 3, 1),
        ParentalLeaveTaken(enhanced, enhanced, 0),
        protection_ended_on=date(2025, 6, 1),
        topped_up_days_before=before,
        single_parent=single,
    )


@pytest.mark.parametrize(
    ("month", "firm"), [(9, "245.59"), (2, "163.73")], ids=["september", "february"]
)
def test_the_rate_is_the_one_of_the_day(month: int, firm: str) -> None:
    """60% from 1 March 2026, 50% before it."""
    result = run(month, _leave(date(2026, month, 9), date(2026, month, 18)))

    assert paid(result, "_inps") == Decimal("245.59")
    assert paid(result, "_intg") == Decimal(firm)


def test_the_top_up_ends_after_three_months() -> None:
    """The thirtieth day of April is the ninety-first."""
    leave = _leave(date(2026, 3, 1), date(2026, 4, 30), before=30)

    assert paid(run(4, leave), "_intg") == Decimal("712.22")


@pytest.mark.parametrize(
    ("enhanced", "single"), [(60, False), (90, True)], ids=["at-80", "only-parent"]
)
def test_the_clause_covers_the_days_at_30_percent_of_two_parents(
    enhanced: int, single: bool
) -> None:
    """A month at 80% of INPS, and the only parent of letter c)."""
    leave = _leave(
        date(2026, 9, 9), date(2026, 9, 18), enhanced=enhanced, single=single
    )

    assert paid(run(9, leave), "_intg") == 0
