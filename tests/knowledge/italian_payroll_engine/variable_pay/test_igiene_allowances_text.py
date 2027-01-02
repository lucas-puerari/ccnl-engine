"""Servizi ambientali: the allowances of a role, a turn or a transfer.

- Quadri (art. 15, Quadri c. 8, p. 63): 135.00 "per 14 mensilità".
- Agreement of 9 December 2025, D n. 3 c (p. 69): the Q and A1 in service keep
  the difference from the old base as a fixed ad personam, 153.32 and 71.60.
- Appendix B (p. 196): the allowances of before May 2008 are an ad personam for
  14 months, 14.91, 6.97, 10.07 and 11.88, "utile" for the TFR.
- Art. 32 a (p. 102): cash handling 5% of the daily base, 2148.77 / 26 x 5% =
  4.13 a day at C1.  Art. 32 e (p. 103): driver 1.00 alone, 0.50 with a mate.
  Appendix B (p. 195): 0.26 a day for washing the clothes.
- Art. 32 h c. 7 (p. 105): on call 5.00 on a day of work, 7.00 on a free weekday,
  10.00 on a holiday or a day of rest; c. 8: the TFR is inside them.
- Art. 33 A c. 4 (p. 110): a transfer past 100 km pays a month of the global pay,
  a fifth more for each dependant who moves: 2228.83, and 3120.36 with two.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.events import (
    StandbyEvent,
    StandbyKind,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import PeriodState
from tests.knowledge.italian_payroll_engine.igiene_cases import payslip, worker
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import Employment, PeriodResult

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")

_DAY = date(2026, 9, 8)


def _tfr_base(result: PeriodResult) -> Decimal:
    (decision,) = [d for d in result.decisions if d.capability == "tfr"]
    base = decision.inputs["base"]
    assert isinstance(base, Decimal)
    return base


def _run(run: PayrollRun, employment: Employment, days: int | None) -> PeriodResult:
    return ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 20),
            employment=employment,
            employer=EMPLOYER,
            facts=PeriodFacts(allowance_eligible_days=days),
            opening_state=PeriodState.zero(),
        )
    )


_RUNS = (
    PayrollRun.regular(2026, 9),
    PayrollRun.thirteenth(2026, 12),
    PayrollRun.fourteenth(2026, 6),
)


@pytest.mark.parametrize("run", _RUNS, ids=["month", "thirteenth", "fourteenth"])
def test_the_quadri(run: PayrollRun) -> None:
    """P. 63 c. 8: 135.00 in each of the fourteen months, and in the TFR."""
    result = _run(run, worker("Q"), None)
    paid = [i.amount for i in result.pay_items if "IND_FUNZIONE_QUADRI" in i.item_id]
    assert paid == [Decimal("135.00")]


@pytest.mark.parametrize("run", _RUNS, ids=["month", "thirteenth", "fourteenth"])
@pytest.mark.parametrize(
    ("level", "hired", "amount"),
    [
        ("Q", date(2014, 1, 1), "153.32"),
        ("A1", date(2014, 1, 1), "71.60"),
        ("A1", date(2026, 2, 1), None),
        ("A2s", date(2014, 1, 1), None),
    ],
    ids=["q", "a1", "hired_later", "other_level"],
)
def test_the_old_base_of_q_and_a1(
    run: PayrollRun, level: str, hired: date, amount: str | None
) -> None:
    """P. 69: "mantengono la differenza", only who was already in the level."""
    result = _run(run, worker(level, hired=hired), None)
    paid = [i.amount for i in result.pay_items if "AD_PERSONAM_2026" in i.item_id]
    assert paid == ([] if amount is None else [Decimal(amount)])


@pytest.mark.parametrize("run", _RUNS, ids=["month", "thirteenth", "fourteenth"])
@pytest.mark.parametrize(
    ("letter", "amount"),
    [("a", "14.91"), ("b", "6.97"), ("c", "10.07"), ("k", "11.88")],
)
def test_the_allowances_of_before_2008(
    run: PayrollRun, letter: str, amount: str
) -> None:
    """P. 196: paid 14 times to the worker who states the right, part of the TFR."""
    hired = date(2005, 1, 1)
    role = frozenset({f"ad_personam_2008_{letter}"})
    plain, paid = (
        _run(run, worker(hired=hired, roles=roles), None)
        for roles in (frozenset[str](), role)
    )
    assert paid.period_gross - plain.period_gross == Decimal(amount)
    in_tfr = Decimal(0) if run == _RUNS[1] else Decimal(amount)
    assert _tfr_base(paid) - _tfr_base(plain) == in_tfr


@pytest.mark.parametrize(
    ("role", "amount"),
    [
        ("driver_alone", "20.00"),
        ("driver_with_mate", "10.00"),
        ("cash_handling", "82.60"),
        ("laundry_appendix_b", "5.20"),
    ],
)
def test_twenty_days_in_a_role(role: str, amount: str) -> None:
    """Pp. 102-103 and 195: for each day worked, outside the TFR (art. 71 c. 3)."""
    run = PayrollRun.regular(2026, 9)
    plain = _run(run, worker(), 20)
    paid = _run(run, worker(roles=frozenset({role})), 20)
    assert paid.period_gross - plain.period_gross == Decimal(amount)
    assert _tfr_base(paid) == _tfr_base(plain)


@pytest.mark.parametrize(
    ("kind", "days", "amount"),
    [
        (StandbyKind.WORKED_DAY, 1, "5.00"),
        (StandbyKind.WORKED_DAY, 5, "25.00"),
        (StandbyKind.REST_DAY, 1, "7.00"),
        (StandbyKind.HOLIDAY, 1, "10.00"),
        (StandbyKind.WEEK, 1, "42.00"),
    ],
    ids=["day_of_work", "five_days", "free_weekday", "holiday", "week"],
)
@pytest.mark.parametrize("hired", [date(2014, 1, 1), date(2005, 1, 1)])
def test_on_call(kind: StandbyKind, days: int, amount: str, hired: date) -> None:
    """P. 105 cc. 7-8: the same at every level, the TFR already inside."""
    turn = StandbyEvent(event_date=_DAY, kind=kind, quantity=Decimal(days))
    plain = payslip(9, worker(hired=hired))
    paid = payslip(9, worker(hired=hired), turn)
    assert paid.period_gross - plain.period_gross == Decimal(amount)
    assert _tfr_base(paid) == _tfr_base(plain)


@pytest.mark.parametrize(
    ("kind", "calls", "amount"),
    [
        # (2148.77 + 69.73) / 169 x 1.5 x 1.13, and x 1.65 on a holiday
        (StandbyKind.WORKED_DAY, 1, "27.25"),
        (StandbyKind.WORKED_DAY, 2, "49.50"),
        (StandbyKind.REST_DAY, 1, "29.25"),
        (StandbyKind.HOLIDAY, 1, "42.49"),
    ],
    ids=["day_of_work", "two_calls", "free_weekday", "holiday"],
)
def test_on_call_and_called(kind: StandbyKind, calls: int, amount: str) -> None:
    """P. 105 c. 6: 22.25 or 32.49 a call beside the day, out of the TFR.

    Declared reading: the 13% of the first yearly band (p. 81).
    """
    turn = StandbyEvent(event_date=_DAY, kind=kind, quantity=Decimal(1), calls=calls)
    plain = payslip(9, worker(hired=date(2014, 1, 1)))
    paid = payslip(9, worker(hired=date(2014, 1, 1)), turn)
    assert paid.period_gross - plain.period_gross == Decimal(amount)
    assert _tfr_base(paid) == _tfr_base(plain)


@pytest.mark.parametrize(
    ("dependants", "amount"), [(0, "2228.83"), (1, "2674.60"), (2, "3120.36")]
)
def test_a_transfer(dependants: int, amount: str) -> None:
    """P. 110: 2148.77 + 69.73 + 10.33, x 1, 6/5 and 7/5, "elargizione"."""
    moved = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        relocation=True,
        dependants=dependants,
    )
    plain, paid = payslip(9), payslip(9, None, moved)
    assert paid.period_gross - plain.period_gross == Decimal(amount)
    assert _tfr_base(paid) == _tfr_base(plain)
