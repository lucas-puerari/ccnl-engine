"""Industria turistica: the staff paid by the percentage or by commission.

CCNL of 14 November 2016 (PDF pages).  Level C2 in September 2026: 1,706.59 in
the general table, 1,686.59 in that of the travel firms.

Pubblici esercizi, arts. 271-285, pp. 227-231: the percentage takes the place
of the paga base; "la liquidazione dei trattamenti normativi [...] avverrà in
base alla retribuzione [...] relativa al livello di appartenenza".

- Art. 264, p. 225: the overtime "è dato dalla percentuale stessa e dalle
  maggiorazioni": ten hours 1,706.59 / 172 x 10 x 30% = 29.77.
- Three days of ferie 1,706.59 / 26 x 3 = 196.91.
- Art. 284, p. 230: "la tredicesima mensilità nell'intera misura e la
  quattordicesima mensilità nella misura del settanta per cento": 1,706.59 and
  1,194.61.
- Night venues, arts. 292-296, p. 234: 16% on the restaurant and 18% on the
  rest "sono comprensive della maggiorazione per il lavoro notturno": 5,000.00
  and 9,000.00 of bills are 800.00 + 1,620.00 = 2,420.00, with no 25% for the
  night; a waiter of a restaurant has 1,706.59 / 172 x 6 x 25% = 14.88.

Travel firms, by commission:

- Art. 204, p. 177: at least "cinque per cento" over the paga base,
  "Dovrà essere comunque effettuato mensilmente il versamento di una somma pari
  al minimo": 1,686.59 x 1.05 = 1,770.92, so 1,000.00 fixed and 500.00 of
  commissions are topped up by 270.92; small agencies, 1,673.16 x 1.05 =
  1,756.82, by 256.82; a hotel has no such rule.
- Art. 210, p. 179: the 13th "sulla base della media delle provvigioni [...]
  maturate nell'anno corrente": 1,686.59 + 300.00.  Art. 211, p. 180: the 14th
  "nei dodici mesi precedenti": 1,656.59 + 300.00.  Art. 193, p. 173: the
  overtime on the "media dell'ultimo semestre solare": (1,686.59 + 172.00) / 172
  x 10 x 130% = 140.47.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollRun
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.events import (
    BonusEvent,
    LeaveBucket,
    LeaveTakenEvent,
    NightShiftEvent,
    OvertimeEvent,
    WorkEvent,
)
from ccnl_engine.inputs import CommissionFacts
from tests.knowledge.ccnl_engine.federturismo_cases import CCNL, amount, items, run

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_WAITER, _NIGHT = "percentualista", "percentualista_locale_notturno"
_DAY = date(2026, 9, 15)
_TRAVEL, _AGENCY = "imprese_viaggi_turismo", "agenzie_viaggio_minori"
_SALES = BonusEvent(date(2026, 9, 30), Decimal(500), kind="commission")


def _waiter(
    received: str | None,
    *events: WorkEvent,
    role: str = _WAITER,
    payroll: PayrollRun | None = None,
) -> Decimal:
    month = 9 if payroll is None else payroll.month
    return run(
        month,
        "pubblici_esercizi",
        events=events,
        employment={"roles": frozenset({role})},
        facts={
            "service_percentage_pay": None if received is None else Decimal(received)
        },
        payroll=payroll,
    ).period_gross


def test_the_percentage_is_the_pay_of_the_month() -> None:
    """No table pay on top, in a restaurant and in a night venue."""
    assert _waiter("2000") == Decimal("2000.00")
    assert _waiter("2420", role=_NIGHT) == Decimal("2420.00")


def test_the_other_items_are_paid_on_the_table() -> None:
    """Overtime by its rise alone, ferie whole."""
    overtime = OvertimeEvent(_DAY, Decimal(10))
    ferie = LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(3))
    assert _waiter("2000", overtime) == Decimal("2029.77")
    assert _waiter("2000", ferie) == Decimal("2196.91")


def test_the_night_is_in_the_percentage_of_a_night_venue() -> None:
    """14.88 in a restaurant, nothing in a night club."""
    night = NightShiftEvent(_DAY, hours=Decimal(6))
    assert _waiter("2000", night) == Decimal("2014.88")
    assert _waiter("2000", night, role=_NIGHT) == Decimal("2000.00")


def test_the_thirteenth_is_whole_and_the_fourteenth_at_seventy() -> None:
    """On the table pay of the level."""
    thirteenth = _waiter(None, payroll=PayrollRun.thirteenth(2026, 12))
    fourteenth = _waiter(None, payroll=PayrollRun.fourteenth(2026, 6))
    assert (thirteenth, fourteenth) == (Decimal("1706.59"), Decimal("1194.61"))


@pytest.mark.parametrize(
    ("subsector", "fixed", "expected"),
    [
        (_TRAVEL, "1000", {"270.92"}),
        (_AGENCY, "1000", {"256.82"}),
        (_TRAVEL, "1300", set()),
    ],
)
def test_the_monthly_minimum_of_the_commission_staff(
    subsector: str, fixed: str, expected: set[str]
) -> None:
    """The month reaches 1.05 times the table of the firm."""
    result = run(
        9,
        subsector,
        events=(_SALES,),
        facts={"commission": CommissionFacts(fixed_part=Decimal(fixed))},
    )
    assert {str(a) for a in items(result, "guarantee").values()} == expected


def test_a_hotel_has_no_such_minimum() -> None:
    """Art. 204 is of the travel firms."""
    with pytest.raises(InvalidInputError, match="fixed part"):
        run(9, facts={"commission": CommissionFacts(fixed_part=Decimal(1000))})


def test_the_extra_months_hold_the_average_commissions() -> None:
    """Each on its own window."""
    thirteenth = run(
        12,
        _TRAVEL,
        payroll=PayrollRun.thirteenth(2026, 12),
        facts={"commission": CommissionFacts(year_average=Decimal(300))},
    )
    fourteenth = run(
        6,
        _TRAVEL,
        payroll=PayrollRun.fourteenth(2026, 6),
        facts={"commission": CommissionFacts(twelve_month_average=Decimal(300))},
    )
    assert thirteenth.period_gross == Decimal("1986.59")
    assert fourteenth.period_gross == Decimal("1956.59")


def test_the_overtime_hour_holds_the_average_of_the_half_year() -> None:
    """172.00 a month are one euro an hour."""
    result = run(
        9,
        _TRAVEL,
        events=(OvertimeEvent(_DAY, Decimal(10)),),
        facts={"commission": CommissionFacts(half_year_average=Decimal(172))},
    )
    assert amount(result, "_evt0") == Decimal("140.47")
