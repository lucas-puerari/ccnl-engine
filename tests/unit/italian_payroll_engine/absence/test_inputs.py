"""Pin absence input boundaries and the fields callers must correct."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent, SickLeaveEvent
from italian_payroll_engine.errors import InvalidInputError

_FIRST = date(2026, 3, 31)
_NEXT = date(2026, 4, 1)
_ABSENCE = AbsenceEvent(_FIRST, Decimal(8))
_SICK = SickLeaveEvent(_FIRST, Decimal(80))


@pytest.mark.parametrize(
    ("field", "changes"),
    [
        ("reason", {"reason": "Bad reason"}),
        ("event_date", {"event_date": "2026-03-31"}),
        ("hours", {"hours": Decimal(0)}),
        ("hourly_rate", {"hourly_rate": Decimal("-0.01")}),
        ("end_date", {"end_date": "2026-03-31"}),
        ("end_date", {"end_date": date(2026, 3, 30)}),
        ("ria_monthly", {"ria_monthly": Decimal("-0.01")}),
        ("ria_monthly", {"ria_monthly": Decimal("NaN")}),
        (
            "contract_month_hours",
            {"contract_month_hours": Decimal(160), "end_date": _NEXT},
        ),
        ("listed_annual_pay", {"listed_annual_pay": Decimal(0)}),
        ("no_pay_due", {"no_pay_due": 0}),
        ("working_days", {"working_days": 0}),
        ("working_days", {"working_days": 2}),
    ],
)
def test_absence_rejects_bad_facts(field: str, changes: dict[str, Any]) -> None:
    """The rejected value is identified by its public field and capability."""
    with pytest.raises(InvalidInputError) as rejected:
        replace(_ABSENCE, **changes)
    assert (rejected.value.field, rejected.value.feature) == (
        f"AbsenceEvent.{field}",
        "absence",
    )


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("child_born_on", "2026-03-31"),
        ("child_born_on", _NEXT),
        ("child_paid_days_before", -1),
    ],
)
def test_child_history_rejects_bad_facts(field: str, value: object) -> None:
    """History cannot start after the event or contain negative paid days."""
    changes: dict[str, Any] = {field: value}
    with pytest.raises(InvalidInputError) as rejected:
        replace(_ABSENCE, **changes)
    assert (rejected.value.field, rejected.value.feature) == (
        f"AbsenceEvent.{field}",
        "absence",
    )


def test_first_child_absence_can_be_on_the_birth_date() -> None:
    """The date is inclusive and no earlier paid days are required."""
    event = replace(
        _ABSENCE,
        end_date=_FIRST,
        child_born_on=_FIRST,
        child_paid_days_before=0,
        working_days=1,
    )
    assert event.days == (_FIRST,)
    assert event.child_born_on == _FIRST
    assert event.child_paid_days_before == 0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("event_date", "2026-03-31"),
        ("amount", Decimal("-0.01")),
        ("sick_days", 0),
        ("waiting_period_days", -1),
    ],
)
def test_sick_leave_rejects_bad_facts(field: str, value: object) -> None:
    """An invalid caller override still names the field to correct."""
    changes: dict[str, Any] = {field: value}
    with pytest.raises(InvalidInputError) as rejected:
        replace(_SICK, **changes)
    assert (rejected.value.field, rejected.value.feature) == (
        f"SickLeaveEvent.{field}",
        "sick_leave",
    )


def test_waiting_days_can_cover_the_entire_spell() -> None:
    """A one-day spell can consist of one waiting day."""
    event = replace(_SICK, waiting_period_days=1)
    assert event.sick_days == event.waiting_period_days == 1
    assert event.amount == Decimal(80)


def test_the_waiting_days_cannot_outnumber_the_sick_days() -> None:
    """Two days of sickness hold at most two waiting days."""
    with pytest.raises(InvalidInputError) as rejected:
        replace(_SICK, sick_days=2, waiting_period_days=3)

    assert str(rejected.value) == (
        "SickLeaveEvent.waiting_period_days (3) must not exceed sick_days (2)"
    )
    assert (rejected.value.field, rejected.value.feature) == (
        "SickLeaveEvent.waiting_period_days",
        "sick_leave",
    )
