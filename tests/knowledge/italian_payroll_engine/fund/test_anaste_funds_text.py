"""ANASTE: the health fund, the dues, the fine, the meals and the lodging.

CCNL 2026-2028, signed on 9 October 2026 (sha256 e02bac8a5fd3587d...), PDF
pages.  Level 4, March 2026: 1,562.10 a month, 9.525 an hour over 164.

- Art. 104 (p. 83): "10 euro mensili a carico del datore di lavoro, e 2 euro a
  carico del lavoratore su 12 mensilità", "ad esclusione dei quadri", whole in
  a part time (declared); with the 10% of solidarity 1.00.
- C. 5: without the enrolment 16.00 "per 13 mensilità", "rientra nella
  retribuzione di fatto": ten hours of overtime at 25% are 1,578.10 / 164 x 1.25
  x 10 = 120.28, the TFR 1,578.10 / 13.5 less 0.50% = 109.01.
- Art. 13 (p. 14): the dues are a "quota mensile" the union sets.
- Art. 91 (p. 74): "multa sino a 3 ore di normale retribuzione": 28.58.
- Art. 79 (p. 68): 0.52 a meal and 10.33 a month of lodging, no pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun, PeriodResult
from italian_payroll_engine.events import (
    BoardTakenEvent,
    DisciplinaryFineEvent,
    OvertimeEvent,
)
from tests.knowledge.italian_payroll_engine.anaste_cases import PART_TIME, anaste_run
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

pytestmark = pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")

_DAY, _FUND = date(2026, 3, 10), "sanita_anaste"
_MARCH, _LAST = PayrollRun.regular(2026, 3), PayrollRun.thirteenth(2026, 12)


def _run(
    *events: OvertimeEvent | DisciplinaryFineEvent | BoardTakenEvent,
    enrolled: bool = True,
    run: PayrollRun = _MARCH,
    **worker: object,
) -> PeriodResult:
    funds = frozenset({_FUND}) if enrolled else frozenset[str]()
    employer = EmployerProfile(headcount=Headcount(20), contractual_funds=funds)
    return anaste_run(*events, month=run.month, run=run, employer=employer, **worker)  # type: ignore[arg-type]


@pytest.mark.parametrize("worker", [{}, PART_TIME], ids=["full", "part"])
def test_the_health_fund_on_twelve_payments(worker: dict[str, object]) -> None:
    """10.00 and 1.00 of the employer, 2.00 of the worker, none on the 13th."""
    shares = [Decimal("10.00"), Decimal("1.00"), Decimal("2.00")]

    assert amounts(_run(**worker), _FUND) == shares  # type: ignore[arg-type]
    assert amounts(_run(run=_LAST, **worker), _FUND) == []  # type: ignore[arg-type]


@pytest.mark.parametrize("run", [_MARCH, _LAST], ids=["march", "13th"])
@pytest.mark.parametrize("worker", [{}, PART_TIME], ids=["full", "part"])
def test_the_element_of_who_is_not_enrolled(
    run: PayrollRun, worker: dict[str, object]
) -> None:
    """16.00 on thirteen payments, whole on half the hours."""
    result = _run(enrolled=False, run=run, **worker)

    assert amounts(result, f"allowance_{_FUND}") == [Decimal("16.00")]


@pytest.mark.parametrize("enrolled", [True, False])
def test_the_quadri_have_neither(*, enrolled: bool) -> None:
    """2,130.15 and 77.47 alone."""
    result = _run(enrolled=enrolled, level="Q")

    assert result.period_gross == Decimal("2207.62")
    assert amounts(result, _FUND) == []


def test_the_element_is_in_the_hour_and_in_the_tfr() -> None:
    """1.22 more on ten hours of overtime, 1.11 more of TFR."""
    overtime = OvertimeEvent(_DAY, hours=Decimal(10))
    paid = amounts(_run(overtime, enrolled=False), "2026-03-regular_evt0")

    assert paid == [Decimal("120.28")]
    assert tfr_quota(_run(enrolled=False)) == Decimal("109.01")
    assert tfr_quota(_run()) == Decimal("107.90")


@pytest.mark.parametrize(
    ("run", "stated", "dues"),
    [
        (_MARCH, Decimal("15.00"), ["15.00"]),
        (_LAST, Decimal("15.00"), []),
        (_MARCH, None, []),
    ],
    ids=["march", "13th", "unstated"],
)
def test_the_dues_the_delegation_states(
    run: PayrollRun, stated: Decimal | None, dues: list[str]
) -> None:
    """The amount of the union, twelve times a year; without it the run asks."""
    since = date(2026, 1, 1)
    result = _run(run=run, union_dues_from=since, union_dues_amount=stated)
    asked = "union_dues_amount_unknown" in {issue.code for issue in result.issues}

    assert amounts(result, "union_dues") == [Decimal(amount) for amount in dues]
    assert asked is (stated is None)


def test_a_fine_stops_at_three_hours() -> None:
    """A fine of 50.00."""
    fined = _run(DisciplinaryFineEvent(_DAY, Decimal(50)))

    assert amounts(fined, "disciplinary_fine") == [Decimal("28.58")]


def test_the_meals_and_the_lodging_come_off_the_net() -> None:
    """Twenty meals 10.40 and a month of lodging 10.33; the gross unchanged."""
    taken = _run(BoardTakenEvent(_DAY, meals=20, lodging_months=1))

    assert amounts(taken, "board_price") == [Decimal("20.73")]
    assert taken.period_gross == _run().period_gross
    assert taken.period_net == _run().period_net - Decimal("20.73")
