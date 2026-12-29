"""UNEBA: the health fund, the dues, the fine, the meals and the lodging.

CCNL UNEBA 2023-2025, signed text (sha256
5d70e03494dc0a1cdacd1b9f68d0faaf89c87809c41fe9cfa446f76c41f13cbc), PDF pages.
Level 4S from March 2026: 1,542.86 a month, 9.407683 an hour over 164.

- Art. 78 (p. 83): 5 euro a month "per 14 (quattordici) mensilità", from July
  2020 one more of the employer and one of the worker, from 2026 "implementato
  nella misura di € 2,00 a carico del datore": 8.00 (declared: added, not in
  place of the 1.00) and 1.00, the same in a part time; with the 10% of
  solidarity 0.80.  Nothing under three months of term.
- Same article: "un elemento distinto della retribuzione di importo pari ad euro
  21 lordi" on fourteen payments, whole in a part time, with "incidenza sia sulla
  retribuzione diretta che indiretta": ten hours of overtime at 25% are 1,563.86 /
  164 x 1.25 x 10 = 119.20, the TFR 1,563.86 / 13.5 less 7.82 = 108.02.
- Art. 12 (p. 21-22): "1% dello stipendio base mensile e per 14 mensilità".
- Art. 72 (p. 77): "multa sino a tre ore di normale retribuzione": 28.22.
- Art. 49 (p. 57): 1.60 a meal and 23.00 a month of lodging, which "non
  costituiscono ad alcun titolo elemento della retribuzione".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun, PeriodResult
from italian_payroll_engine.events import (
    BoardTakenEvent,
    DisciplinaryFineEvent,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("uneba-uneba")

_DAY, _FUND = date(2026, 3, 10), "sanita_uneba"
_RUNS = [
    PayrollRun.regular(2026, 3),
    PayrollRun.fourteenth(2026, 6),
    PayrollRun.thirteenth(2026, 12),
]


def _run(
    *events: WorkEvent,
    funds: tuple[str, ...] = (_FUND,),
    run: PayrollRun = _RUNS[0],
    **worker: object,
) -> PeriodResult:
    fields = {
        "ccnl_id": "uneba-uneba",
        "level_code": "4S",
        "employment_period": EmploymentPeriod(date(2024, 3, 1)),
        "employer": EmployerProfile(
            headcount=Headcount(20), contractual_funds=frozenset(funds)
        ),
    }
    return commercio_run(*events, month=run.month, run=run, **(fields | worker))  # type: ignore[arg-type]


def _half() -> dict[str, Any]:
    return {
        "weekly_hours": WeeklyHours(Decimal(19)),
        "full_time_weekly_hours": WeeklyHours(Decimal(38)),
    }


@pytest.mark.parametrize("run", _RUNS, ids=["march", "14th", "13th"])
def test_the_health_fund_on_fourteen_payments(run: PayrollRun) -> None:
    """8.00 and 0.80 of the employer, 1.00 of the worker."""
    shares = [Decimal("8.00"), Decimal("0.80"), Decimal("1.00")]

    assert amounts(_run(run=run), _FUND) == shares


def test_the_health_fund_of_a_part_time() -> None:
    """The same as a full time."""
    assert amounts(_run(**_half()), _FUND) == amounts(_run(), _FUND)


@pytest.mark.parametrize(
    ("end", "count"),
    [(date(2026, 5, 31), 3), (date(2026, 5, 30), 0)],
    ids=["three-months", "a-day-less"],
)
def test_a_short_term_has_no_health_fund(end: date, count: int) -> None:
    """Nor the element in its place."""
    worker: dict[str, Any] = {
        "employment_period": EmploymentPeriod(date(2026, 3, 1), end),
        "contract_type": FixedTerm(renewals=0, term_ends_on=end),
    }

    assert len(amounts(_run(**worker), _FUND)) == count
    assert len(amounts(_run(funds=(), **worker), "allowance")) == min(count, 1)


@pytest.mark.parametrize("run", _RUNS, ids=["march", "14th", "13th"])
@pytest.mark.parametrize("half", [False, True], ids=["full", "part"])
def test_the_element_of_who_is_not_enrolled(run: PayrollRun, *, half: bool) -> None:
    """21.00 on fourteen payments, whole on half the hours."""
    result = _run(funds=(), run=run, **(_half() if half else {}))

    assert amounts(result, f"allowance_{_FUND}") == [Decimal("21.00")]


def test_the_element_is_in_the_hour_and_in_the_tfr() -> None:
    """1.60 more on ten hours of overtime, 1.45 more of TFR."""
    overtime = OvertimeEvent(_DAY, hours=Decimal(10))
    paid = amounts(_run(overtime, funds=()), "2026-03-regular_evt0")

    assert paid == [Decimal("119.20")]
    assert tfr_quota(_run(funds=())) == Decimal("108.02")
    assert tfr_quota(_run()) == Decimal("106.57")


@pytest.mark.parametrize("run", _RUNS, ids=["march", "14th", "13th"])
def test_the_dues_of_the_delegation(run: PayrollRun) -> None:
    """1% of 1,542.86 on each of the fourteen payments, off the net."""
    delegated = _run(run=run, union_dues_from=date(2026, 3, 1))

    assert amounts(delegated, "union_dues") == [Decimal("15.43")]
    assert delegated.period_net == _run(run=run).period_net - Decimal("15.43")


def test_a_fine_stops_at_three_hours() -> None:
    """A fine of 50.00."""
    fined = _run(DisciplinaryFineEvent(_DAY, Decimal(50)))

    assert amounts(fined, "disciplinary_fine") == [Decimal("28.22")]


def test_the_meals_and_the_lodging_come_off_the_net() -> None:
    """Twenty meals 32.00 and a month of lodging 23.00; the gross unchanged."""
    taken = _run(BoardTakenEvent(_DAY, meals=20, lodging_months=1))

    assert amounts(taken, "board_price") == [Decimal("55.00")]
    assert taken.period_gross == _run().period_gross
    assert taken.period_net == _run().period_net - Decimal("55.00")
