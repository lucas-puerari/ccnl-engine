"""The day an extra month is paid: the clause, else the day of its month."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.payment_day.models import (
    AccrualYear,
    PaymentDay,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.schedule.rules import (
    check_accrual_month,
    extra_payment_date,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_COMMERCIO = load_ccnl("commercio-confcommercio")
_FEDERMECCANICA = load_ccnl("metalmeccanico-federmeccanica")
_ALIMENTARI = load_ccnl("alimentari-pmi-unionalimentari")


@pytest.mark.parametrize(
    ("kind", "month", "expected"),
    [
        # Art. 220 and 221: Christmas Eve and 1 July, whatever the run day.
        ("thirteenth", 12, date(2026, 12, 24)),
        ("fourteenth", 6, date(2026, 7, 1)),
    ],
)
def test_the_clause_day_wins(kind: str, month: int, expected: date) -> None:
    """The CCNL day replaces the day of the payslips."""
    assert extra_payment_date(_COMMERCIO, kind, 2026, month, 10) == expected


@pytest.mark.parametrize(
    ("month", "day", "expected"),
    [
        (12, 16, date(2026, 12, 16)),
        (12, 31, date(2026, 12, 31)),
        # No such day in the month: its last day.
        (6, 31, date(2026, 6, 30)),
        (2, 30, date(2026, 2, 28)),
    ],
)
def test_without_a_clause_the_day_of_the_month(
    month: int, day: int, expected: date
) -> None:
    """Federmeccanica fixes no day: the extra month goes with its payslips."""
    assert (
        extra_payment_date(_FEDERMECCANICA, "thirteenth", 2026, month, day) == expected
    )


@pytest.mark.parametrize(
    ("ccnl", "kind", "month"),
    [
        (_COMMERCIO, ExtraMonthKind.FOURTEENTH, 6),
        (_COMMERCIO, ExtraMonthKind.THIRTEENTH, 7),
        (_ALIMENTARI, ExtraMonthKind.FOURTEENTH, 7),
    ],
    ids=["last-month", "thirteenth", "no-clause"],
)
def test_the_runs_the_clause_allows(
    ccnl: CCNL, kind: ExtraMonthKind, month: int
) -> None:
    """The last month of the clause, the 13th, a CCNL that names no period."""
    check_accrual_month(ccnl, kind, 2026, month, field="run")


@pytest.mark.parametrize("month", [5, 7])
def test_a_run_of_another_month_names_the_right_one(month: int) -> None:
    """Commercio art. 221: the twelve months before 1 July."""
    with pytest.raises(InvalidInputError) as refused:
        check_accrual_month(
            _COMMERCIO, ExtraMonthKind.FOURTEENTH, 2027, month, field="run"
        )

    error = refused.value
    assert (error.field, error.feature) == ("run", "extra_month")
    assert str(error).startswith(
        "the CCNL commercio-confcommercio accrues the quattordicesima over the "
        f"twelve months that end in month 6, not {month}: its run is "
        "PayrollRun.fourteenth(2027, 6), whatever the day it is paid on."
    )


@pytest.mark.parametrize(("first", "last"), [(7, 6), (1, 12), (12, 11), (2, 1)])
def test_the_last_month_of_the_twelve(first: int, last: int) -> None:
    """The month before the first."""
    clause = _COMMERCIO.parameters.fourteenth_accrual
    assert clause is not None
    year = AccrualYear(first_month=first, provenance=clause.provenance)
    assert year.last_month == last


def _advance_in_june_paid_on_first_july() -> CCNL:
    """Return Funivie, whose advance is in June, with a clause day of 1 July.

    Returns:
        The contract with a day for its quattordicesima.
    """
    ccnl = load_ccnl("funivie-anef")
    clause = ccnl.parameters.fourteenth_accrual
    assert clause is not None
    day = PaymentDay(month=7, day=1, provenance=clause.provenance)
    parameters = ccnl.parameters.model_copy(update={"fourteenth_payment_day": day})
    return ccnl.model_copy(update={"parameters": parameters})


@pytest.mark.parametrize(
    ("month", "expected"), [(6, date(2026, 7, 1)), (12, date(2026, 12, 10))]
)
def test_the_clause_day_of_an_advance_holds_for_its_month_alone(
    month: int, expected: date
) -> None:
    """A late hire is paid in December, on the day of its payslips."""
    ccnl = _advance_in_june_paid_on_first_july()
    assert extra_payment_date(ccnl, "fourteenth", 2026, month, 10) == expected
