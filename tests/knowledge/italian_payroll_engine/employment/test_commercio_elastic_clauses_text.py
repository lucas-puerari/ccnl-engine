"""Commercio Confcommercio art. 97, the elastic clauses of the part time.

2026 text, PDF pp. 98-99.  Hours moved: "in misura non inferiore alla sola
maggiorazione dell'1,5%"; hours added: the hourly quota and "la maggiorazione
[...] del 36,5% (35%+ 1,5%)", both on the retribuzione di fatto.  In place of
the 1.5% "un'indennità annuale [...] pari ad almeno 155 euro [...] da
corrispondere per quote mensili, a decorrere dal 1° gennaio 2025".

Level IV on 20 of 40 hours, March 2026: the hour is 1,823.00 / 168 =
10.8512.

- 10 hours moved: 108.51 x 1.5% = 1.63, nothing with the allowance;
- 10 hours added: 108.51 x 1.365 = 148.12, x 1.35 = 146.49 with it;
- the allowance is 155 / 12 = 12.92 a month, whole on a part time; 154 is
  below the least the parties may agree;
- a superminimo of 168 for the full time is part of the retribuzione di
  fatto: one euro more an hour, 10 x 11.8512 x 1.5% = 1.78;
- the premiums stay out of every other institute: the TFR base is the
  monthly pay with the hours or without (62.96 a month, less the 0.50% of
  the contribution on the hours added, 0.74).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_MOVED = OvertimeKind.ELASTIC_PLACEMENT
_ADDED = OvertimeKind.ELASTIC_INCREASE


def _run(
    kind: OvertimeKind | None = None, allowance: str | None = None
) -> PeriodResult:
    events = (
        ()
        if kind is None
        else (OvertimeEvent(date(2026, 3, 10), Decimal(10), kind=kind),)
    )
    return commercio_run(
        *events,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        elastic_clause_allowance=None if allowance is None else Decimal(allowance),
    )


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("kind", "allowance", "pay"),
    [
        (_MOVED, None, "1.63"),
        (_MOVED, "155", "0"),
        (_ADDED, None, "148.12"),
        (_ADDED, "155", "146.49"),
    ],
    ids=["moved", "moved-allowance", "added", "added-allowance"],
)
def test_the_hours_of_the_clauses(
    kind: OvertimeKind, allowance: str | None, pay: str
) -> None:
    """1.5% and 36.5%; with the allowance nothing and 35%."""
    result = _run(kind, allowance)
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]

    assert sum(paid, Decimal(0)) == Decimal(pay)


@pytest.mark.census("commercio-confcommercio")
def test_the_allowance_in_place_of_the_premium() -> None:
    """155 a year by monthly quotas, whole on a part time."""
    (quota,) = amounts(_run(allowance="155"), "allowance_indennita_clausole")

    assert quota.quantize(Decimal("0.01")) == Decimal("12.92")
    with pytest.raises(InvalidInputError):
        _run(allowance="154")


@pytest.mark.census("commercio-confcommercio")
def test_the_premiums_stay_out_of_the_tfr() -> None:
    """62.96 a month; the hours added take off their 0.50% alone."""
    plain, added = (amounts(_run(kind), "tfr_2026")[0] for kind in (None, _ADDED))

    assert plain == Decimal("62.96")
    assert plain - added == Decimal("0.74")
