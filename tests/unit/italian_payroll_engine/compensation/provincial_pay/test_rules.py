"""The wage of the contratto provinciale the run asks for, and when again."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.provincial_pay.models import ProvincialPay
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    AGRI,
)

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")
_JANUARY, _JUNE = date(2026, 1, 1), date(2026, 6, 1)


def _clause(*days: date) -> ProvincialPay:
    clause = load_ccnl(AGRI).parameters.provincial_pay
    assert clause is not None
    return ProvincialPay(restated_from=days, provenance=clause.provenance)


def test_the_days_of_the_clause() -> None:
    """The minimi of 2025, the 3.4% of June 2026 and the 1.7% of January 2027."""
    clause = load_ccnl(AGRI).parameters.provincial_pay
    assert clause is not None
    assert clause.restated_from == (date(2025, 1, 1), _JUNE, date(2027, 1, 1))


@pytest.mark.parametrize(
    ("day", "last"),
    [
        (date(2026, 5, 31), date(2025, 1, 1)),
        (_JUNE, _JUNE),
        (date(2026, 6, 2), _JUNE),
        (date(2024, 12, 31), date.min),
    ],
)
def test_the_last_day_a_wage_moved(day: date, last: date) -> None:
    """The day itself counts; before them all, the first day of the calendar."""
    assert _clause(date(2025, 1, 1), _JUNE).restated_on(day) == last


@pytest.mark.parametrize("days", [(_JUNE, _JANUARY), (_JUNE, _JUNE)])
def test_the_days_are_in_order(days: tuple[date, ...]) -> None:
    """A day before another or twice the same is refused."""
    with pytest.raises(ValidationError, match="distinct days in order"):
        _clause(*days)


def test_the_bundled_ccnls_of_a_national_pay_do_not_ask() -> None:
    """Commercio sets its pay itself."""
    assert load_ccnl("commercio-confcommercio").parameters.provincial_pay is None
