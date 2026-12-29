"""Chimica-farmaceutica: the union dues, the sanctions and the hours not worked.

Text of 19 July 2018 (PDF pages).  D1 in September 2026: 2,420.26 a month, an hour
of 175 13.8301; Abrasivi 2,166.50, an hour of 173 12.5231.

- Art. 56 (p. 140): 1% "sul TEM in vigore al 31 dicembre dell'anno precedente":
  D1 2,360.26 from December 2025, 23.60; A1 3,248.48, 32.48, its EAR left out;
  Fibre 2,300.26, Abrasivi 2,114.50, level D of the Lubrificanti 2,425.00.
- Art. 39 (p. 95): "La multa non può superare l'importo di 4 ore di retribuzione",
  4 x 13.8301 = 55.32; a suspension of eight days at most: 64 hours, 885.12.
- Art. 35 (p. 92): who comes late is paid "a partire da mezz'ora dopo": 6.92 less.
- Art. 27 (2025, p. 34): twenty unpaid days for the assisted fertilisation: a day of
  eight hours is 110.64.
- Art. 25 (p. 82): who resigns after more than 15 days of suspension has "tutte le
  indennità compreso il preavviso", as who is dismissed: a month and a half with
  the thirteenth, 1.5 x 2,420.26 x 13 / 12 = 3,932.92.
- Abrasivi (p. 213): the half hour of rest "aggiunta a orari di effettive 8 ore" is
  paid without a premium: 6.26.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    DisciplinaryFineEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.chimica_cases import HIRED, month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_DAY = date(2026, 9, 9)
_END = date(2026, 9, 30)


@pytest.mark.parametrize(
    ("number", "level", "sector", "due"),
    [
        (1, "D1", None, "23.60"),
        (9, "D1", None, "23.60"),
        (9, "A1", None, "32.48"),
        (9, "D1", "fibre", "23.00"),
        (9, "D1", "abrasivi", "21.15"),
        (9, "D", "lubrificanti", "24.25"),
    ],
    ids=["january", "after-the-raise-of-july", "quadro", "fibre", "abrasivi", "lub"],
)
def test_the_union_dues(number: int, level: str, sector: str | None, due: str) -> None:
    """The table of 31 December 2025 holds for the whole of 2026."""
    result = month(
        number,
        level,
        sector,
        employment={
            "category": "quadro" if level == "A1" else "impiegato",
            "union_dues_from": date(2026, 1, 1),
        },
    )
    dues = [
        e.amount
        for e in result.ledger_entries
        if e.source_item_id.startswith("union_dues_")
    ]

    assert dues == [Decimal(due)]


def test_a_fine_stops_at_four_hours() -> None:
    """A fine of a hundred euro takes 55.32 off the net."""
    fined = month(9, events=(DisciplinaryFineEvent(_DAY, Decimal(100)),))

    assert month(9).period_net - fined.period_net == Decimal("55.32")


@pytest.mark.parametrize(
    ("hours", "withheld"),
    [("64", "885.12"), ("0.5", "6.92"), ("8", "110.64")],
    ids=["suspension-of-eight-days", "late-arrival", "assisted-fertilisation-day"],
)
def test_the_hours_not_paid(hours: str, withheld: str) -> None:
    """The hours at a 175th of the month."""
    absence = AbsenceEvent(_DAY, Decimal(hours), no_pay_due=True)
    items = month(9, events=(absence,)).pay_items

    assert [i.amount for i in items if i.kind == "absence_deduction"] == [
        Decimal(withheld)
    ]


@pytest.mark.parametrize(
    ("cause", "just"),
    [(TerminationCause.RESIGNATION, True), (TerminationCause.DISMISSAL, False)],
    ids=["resignation-after-a-suspension", "dismissal"],
)
def test_who_resigns_after_a_long_suspension_has_the_notice(
    cause: TerminationCause, *, just: bool
) -> None:
    """The same indemnity of a dismissal."""
    period = EmploymentPeriod(HIRED, _END, cause, just_cause=just)
    result = month(
        9,
        sector="chimica",
        ended=_END,
        events=(NoticeIndemnityEvent(_END),),
        employment={
            "category": "impiegato",
            "roles": frozenset(),
            "employment_period": period,
        },
    )

    indemnity = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]

    assert indemnity == [Decimal("3932.92")]


def test_the_paid_rest_of_the_abrasivi() -> None:
    """Half an hour added to eight worked hours, no premium."""
    rest = OvertimeEvent(_DAY, Decimal("0.5"), multiplier=Decimal(1))
    paid = month(
        9, sector="abrasivi", events=(rest,), employment={"category": "operaio"}
    )
    plain = month(9, sector="abrasivi", employment={"category": "operaio"})

    assert paid.period_gross - plain.period_gross == Decimal("6.26")
