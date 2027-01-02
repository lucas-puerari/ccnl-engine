"""Only unpaid time reduces the Art. 61(a) service allowance."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.period.step.input.services import variable_events
from tests.unit.italian_payroll_engine.working_time.category.builders import context

_D = Decimal
_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("event", "roles", "deduction", "paid"),
    [
        (AbsenceEvent(_DAY, _D(6), working_days=1), (), "57.94", "1448.50"),
        (
            AbsenceEvent(_DAY, _D(6), working_days=1),
            ("radiation_risk",),
            "61.91",
            "1547.82",
        ),
        (
            AbsenceEvent(_DAY, _D(2), no_pay_due=False),
            ("radiation_risk",),
            "20.64",
            "1589.09",
        ),
        (
            AbsenceEvent(_DAY, _D(6), reason="bereavement", working_days=1),
            ("radiation_risk",),
            "0",
            "1609.73",
        ),
        (
            AbsenceEvent(
                date(2026, 3, 1),
                _D(150),
                end_date=date(2026, 3, 30),
                working_days=25,
                no_pay_due=True,
            ),
            ("radiation_risk",),
            "1547.82",
            "61.91",
        ),
        (
            AbsenceEvent(
                date(2026, 3, 1),
                _D(156),
                end_date=date(2026, 3, 31),
                working_days=26,
                no_pay_due=True,
            ),
            ("radiation_risk",),
            "1609.73",
            "0",
        ),
    ],
    ids=["no-role", "day", "hours", "paid", "all-but-one", "whole"],
)
def test_radiation_follows_unpaid_time(
    event: AbsenceEvent,
    roles: tuple[str, ...],
    deduction: str,
    paid: str,
) -> None:
    """The 103.29 supplement follows 26ths, not the other monthly allowances."""
    ctx = context("sanita-privata-aiop-aris", "A1", event, roles=frozenset(roles))
    _, _, entries = variable_events(ctx)
    lost = sum(
        (e.amount for e in entries if e.pay_item_kind == "absence_deduction"), _D(0)
    )
    assert lost == _D(deduction)
    assert ctx.monthly_gross - lost == _D(paid)
