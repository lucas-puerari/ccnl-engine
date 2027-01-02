"""The daily allowance of the ferie, from the total of the year before.

Funzioni locali 2025-2027 art. 30 c. 1-bis: the total over 12 and over 26, paid
from EUR 3 a day, in force on 1 January 2027.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.prior_year.models import PriorYearFerieAllowance
from italian_payroll_engine.leave.prior_year.rules import (
    FERIE_ALLOWANCE,
    ferie_allowance,
    ferie_allowance_clause,
)
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_DAY = date(2027, 1, 1)
_CLAUSE = PriorYearFerieAllowance.model_validate({
    "divisor": "312",
    "minimum": "3",
    "valid_from": "2027-01-01",
    "provenance": {"status": "assumed"},
})


def _ccnl(leave: object) -> CCNL:
    work = SimpleNamespace(leave_rules=leave)
    meta = SimpleNamespace(ccnl_id="some-ccnl")
    return cast("CCNL", SimpleNamespace(work_rules=work, meta=meta))


_WITH = _ccnl(SimpleNamespace(prior_year_allowance=_CLAUSE))
_WITHOUT = _ccnl(SimpleNamespace(prior_year_allowance=None))


def _pay(
    total: str | None,
    days: str | None = "5",
    *,
    ccnl: CCNL = _WITH,
    competence: date = _DAY,
) -> Decimal:
    permit = LeaveTakenEvent(_DAY, LeaveBucket.EX_FESTIVITA, Decimal(8))
    taken = (
        ()
        if days is None
        else (LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(days)),)
    )
    request = SimpleNamespace(
        prior_year_work_allowances=None if total is None else Decimal(total),
        events=(permit, *taken),
    )
    return ferie_allowance(ccnl, cast("PeriodCalculationRequest", request), competence)


@pytest.mark.parametrize(
    ("total", "days", "paid"),
    [
        ("1200", "28", "107.69"),
        ("1200", "1", "3.85"),
        ("936", "5", "15.00"),
        ("935.99", "5", "0"),
        ("0", "5", "0"),
        ("1200", None, "0"),
        (None, "5", "0"),
    ],
    ids=["year", "day", "threshold", "under", "none", "no-ferie", "unstated"],
)
def test_a_day_is_a_312th_of_the_total(
    total: str | None, days: str | None, paid: str
) -> None:
    """28 days of 1,200/312 are 107.69: the cent is rounded on the sum."""
    assert _pay(total, days) == Decimal(paid)


def test_the_clause_starts_on_its_first_day() -> None:
    """A run of December 2026 pays nothing, one of 1 January 2027 does."""
    assert _pay("1200", competence=date(2026, 12, 31)) == 0
    assert _pay("1200", competence=_DAY) == Decimal("19.23")


def test_a_total_needs_a_clause() -> None:
    """The caller learns the total is not read; nothing stated is no error."""
    assert _pay(None, ccnl=_WITHOUT) == 0
    with pytest.raises(InvalidInputError) as caught:
        _pay("0", ccnl=_WITHOUT)
    assert caught.value.field == "PeriodFacts.prior_year_work_allowances"
    assert caught.value.feature == "leave"
    assert "some-ccnl has no clause that pays the ferie on the allowances of " in str(
        caught.value
    )


def test_the_clause_is_read_from_the_leave_rules() -> None:
    """A CCNL without work rules or leave rules has none."""
    empty = cast("CCNL", SimpleNamespace(work_rules=None))
    assert ferie_allowance_clause(_WITH) is _CLAUSE
    assert ferie_allowance_clause(_WITHOUT) is None
    assert ferie_allowance_clause(_ccnl(None)) is None
    assert ferie_allowance_clause(empty) is None
    assert FERIE_ALLOWANCE == "ferie_prior_year_allowance"
