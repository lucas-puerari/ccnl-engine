"""The base of the gratifica feriale and the validation of its clause."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.holiday_bonus.models import HolidayBonus
from italian_payroll_engine.compensation.holiday_bonus.rules import bonus_base, schedule
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_PROVENANCE = RuleProvenance(status=ProvenanceStatus.MISSING, note="test")


def _allowance(code: str) -> Allowance:
    return Allowance.model_validate({
        "code": code,
        "description": code,
        "monthly": {
            "periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "1"}]
        },
    })


def _clause(**changes: object) -> HolidayBonus:
    fields = {
        "rate": Decimal("0.12"),
        "base_allowances": ("IPO",),
        "payment_month": 7,
        "provenance": _PROVENANCE,
    }
    return HolidayBonus.model_validate({**fields, **changes})


def test_base_is_the_minimo_and_the_listed_allowances() -> None:
    """The seniority and an allowance not listed stay out."""
    chain = MonthlyPayChain(
        base=Decimal("2000.00"),
        seniority=Decimal("50.00"),
        allowances=(
            (_allowance("IPO"), Decimal("120.00")),
            (_allowance("SUPERMINIMO"), Decimal("300.00")),
        ),
    )
    assert bonus_base(chain, _clause()) == Decimal("2120.00")
    assert bonus_base(chain, _clause(base_allowances=())) == Decimal("2000.00")


@pytest.mark.parametrize(
    "changes",
    [
        {"rate": Decimal(0)},
        {"rate": Decimal("1.01")},
        {"payment_month": 1},
        {"payment_month": 13},
        {"extra": True},
        {"minutes": 670},
        {"rate": None},
        {"rate": None, "minutes": 0},
        {"calendar_year": True},
    ],
    ids=[
        "zero-rate",
        "rate-above-one",
        "january",
        "month-13",
        "unknown-field",
        "rate-and-minutes",
        "no-measure",
        "zero-minutes",
        "calendar-year-in-july",
    ],
)
def test_clause_rejects_invalid_values(changes: dict[str, object]) -> None:
    """A rate in (0, 1] and a payment month from February to December."""
    with pytest.raises(ValidationError):
        _clause(**changes)


def test_clause_accepts_the_bounds() -> None:
    """A whole month's pay in February or December is valid."""
    assert _clause(rate=Decimal(1), payment_month=2).payment_month == 2
    assert _clause(payment_month=12).rate == Decimal("0.12")


_CUTOFF = date(2008, 12, 31)
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("started", "category", "roles", "covered", "asked"),
    [
        (_CUTOFF, _OPERAIO, None, True, False),
        (date(2009, 1, 1), _OPERAIO, None, False, False),
        (None, _OPERAIO, None, False, False),
        (_CUTOFF, _IMPIEGATO, None, False, True),
        (_CUTOFF, _IMPIEGATO, frozenset({"was_operaio"}), True, True),
        (_CUTOFF, _IMPIEGATO, frozenset({"other"}), False, True),
        (date(2009, 1, 1), _IMPIEGATO, None, False, False),
    ],
    ids=["last-day", "day-after", "no-date", "outside", "role", "other-role", "young"],
)
def test_the_cohort_of_a_bonus(
    started: date | None,
    category: WorkerCategory,
    roles: frozenset[str] | None,
    covered: bool,
    asked: bool,
) -> None:
    """In service on the day, of the category or with the role that stands for it."""
    clause = _clause(in_service_on=_CUTOFF, categories=(_OPERAIO,), role="was_operaio")
    assert clause.covers(started, category, roles) is covered
    assert clause.needs_roles(started, category) is asked


def test_a_bonus_without_a_cohort_covers_everyone() -> None:
    """No day, no category and no role: hire date and roles do not matter."""
    assert _clause().covers(None, None, None)
    assert not _clause().needs_roles(None, None)


def test_the_window_of_a_bonus() -> None:
    """July pays July to June; a bonus of the calendar year January to December."""
    july = schedule(_clause())
    assert (july.accrual_window_start_month, july.payment_month) == (7, 6)
    december = schedule(_clause(payment_month=12, calendar_year=True))
    assert (december.accrual_window_start_month, december.payment_month) == (1, 12)
