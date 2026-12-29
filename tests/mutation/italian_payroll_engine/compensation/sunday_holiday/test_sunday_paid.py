"""The day codes a clause pays on a Sunday apart from its other days."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.compensation.sunday_holiday.models import SundayHolidayPay
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_ALL = ("04-25", "12-08", "patron")


@pytest.mark.parametrize(
    ("sunday_paid", "day", "codes"),
    [
        (("04-25",), date(2027, 4, 25), {"04-25"}),
        (("04-25",), date(2026, 12, 8), set(_ALL)),
        (("04-25",), date(2026, 12, 12), set(_ALL)),
        (None, date(2027, 4, 25), set(_ALL)),
        ((), date(2026, 11, 1), set()),
    ],
    ids=["sunday", "tuesday", "saturday", "no-sunday-list", "empty-sunday-list"],
)
def test_sunday_paid_replaces_the_holidays_on_a_sunday_only(
    sunday_paid: tuple[str, ...] | None, day: date, codes: set[str]
) -> None:
    """``sunday_paid`` on a Sunday; ``holidays`` on every other day."""
    clause = SundayHolidayPay(
        holidays=_ALL, sunday_paid=sunday_paid, provenance=_SOURCE
    )
    assert clause.holidays_on(day) == frozenset(codes)
