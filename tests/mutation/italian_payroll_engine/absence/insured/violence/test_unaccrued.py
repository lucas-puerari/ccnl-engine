"""The days a CCNL adds after the statutory 90 with no effect on the accruals.

Pulizia artigianato art. 12 bis: "non ha effetti sugli istituti indiretti e
differiti".  A day split between INPS and the employer keeps its accrual.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.accrual.rules import unaccrued_days
from italian_payroll_engine.absence.insured.violence.rules import unaccrued_leave
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import GenderViolenceLeaveEvent

_DAYS = tuple(date(2026, 3, day) for day in (2, 3, 4))
_LEAVE = GenderViolenceLeaveEvent(days=_DAYS, days_taken_before=Decimal("88.5"))


@pytest.mark.parametrize(
    ("ccnl_id", "unaccrued"),
    [
        ("pulizia-artigianato-confartigianato", {_DAYS[2]}),
        ("commercio-confcommercio", set()),
    ],
)
def test_the_days_the_employer_alone_pays(ccnl_id: str, unaccrued: set[date]) -> None:
    """Of days 89.5, 90.5 and 91.5 the last alone is whole of the employer."""
    assert unaccrued_days(iter((_LEAVE,)), load_ccnl(ccnl_id)) == unaccrued


def test_a_ccnl_without_the_clause() -> None:
    """No rule, no day."""
    first = GenderViolenceLeaveEvent(days=_DAYS)

    assert unaccrued_leave(first, 90, None) == frozenset()
    assert unaccrued_days((first,)) == frozenset()
