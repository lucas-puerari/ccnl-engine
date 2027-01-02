"""The indennità per turn of the scuola, Tabella E1.8 (CCNL 18/1/2024).

ATA of the istituzioni educative: 17,05 for a night or a holiday turn,
34,65 for a night and holiday turn; the turns, not the hours, are paid.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    NightShiftEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.models import SupplementBand
from italian_payroll_engine.working_time.supplement.turn.rules import shift_pay

_DAY = date(2026, 3, 19)


def test_a_band_is_paid_per_hour_or_per_turn() -> None:
    """Both units at once are rejected."""
    band = {
        "code": "X",
        "description": "x",
        "work": "night",
        "rate": {
            "periods": [{"valid_from": "2024-01-01", "valid_until": None, "value": "1"}]
        },
        "fixed_per_hour": True,
        "per_shift": True,
        "hours_paid_apart": False,
        "provenance": {"status": "missing"},
    }
    with pytest.raises(ValueError, match="per hour or per turn"):
        SupplementBand.model_validate(band)


def _turn_band(**extra: object) -> SupplementBand:
    return SupplementBand.model_validate({
        "code": "TURN",
        "description": "by the turn",
        "work": "night",
        "rate": {
            "periods": [{"valid_from": "2024-01-01", "valid_until": None, "value": "5"}]
        },
        "per_shift": True,
        "hours_paid_apart": False,
        "provenance": {"status": "missing"},
        **extra,
    })


_WHERE = ("NightShiftEvent.supplement_amount", "night_work")


@pytest.mark.parametrize(
    ("event", "extra", "field"),
    [
        pytest.param(
            NightShiftEvent(_DAY, hours=Decimal(8)),
            {},
            "NightShiftEvent.shifts",
            id="no-turns",
        ),
        pytest.param(
            NightShiftEvent(_DAY, hours=Decimal(9), shifts=1),
            {"maximum_shift_hours": "8"},
            "NightShiftEvent.hours",
            id="too-many-hours",
        ),
        pytest.param(
            NightShiftEvent(_DAY, shifts=1),
            {"maximum_shift_hours": "8"},
            "NightShiftEvent.hours",
            id="no-hours-for-the-limit",
        ),
    ],
)
def test_a_rejection_of_the_turn_names_the_fact(
    event: NightShiftEvent, extra: dict[str, object], field: str
) -> None:
    """The caller learns which input to state and for what."""
    with pytest.raises(InvalidInputError) as raised:
        shift_pay(event, _turn_band(**extra), Decimal(5), HourlyTerms(), _WHERE)

    assert raised.value.field == field
    assert raised.value.feature == "night_work"
    remediation = raised.value.remediation or ""
    assert "None" not in remediation
    if field == "NightShiftEvent.shifts":
        assert str(_DAY) in str(raised.value)
        assert "band TURN pays the turn" in str(raised.value)
    else:
        assert "at most 8 hours per turn" in str(raised.value)
        assert "eligible hours per turn" in remediation.casefold()


def test_a_share_of_the_salary_without_it_asks_for_the_amount() -> None:
    """A band with a divisor needs the base salary of the worker."""
    event = NightShiftEvent(_DAY, shifts=1)

    with pytest.raises(MissingRuleError, match="base salary") as raised:
        shift_pay(
            event, _turn_band(shift_divisor=22), Decimal(5), HourlyTerms(), _WHERE
        )

    assert "NightShiftEvent.supplement_amount" in (raised.value.remediation or "")
    assert raised.value.as_of == _DAY
    assert raised.value.feature == "night_work"


def test_turns_at_the_inclusive_hours_limit_are_all_paid() -> None:
    """Two turns allow 16 hours; 2 * 5.003 rounds from 10.006 to 10.01."""
    event = NightShiftEvent(_DAY, hours=Decimal(16), shifts=2)
    band = _turn_band(maximum_shift_hours="8")

    assert shift_pay(event, band, Decimal("5.003"), HourlyTerms(), _WHERE) == (
        Decimal("10.01"),
        Decimal(2),
    )


@pytest.mark.parametrize(
    ("hours", "turns", "pay"),
    [("3.5", "0.5", "2.50"), ("4", "1", "5.00"), ("8", "1", "5.00")],
)
def test_half_a_turn_is_paid_below_the_hours_of_a_half_day(
    hours: str, turns: str, pay: str
) -> None:
    """From 4 hours on, one turn of 5% of 2,600 / 26; under them half of it."""
    band = _turn_band(half_day_hours="4", shift_divisor="26")
    event = NightShiftEvent(_DAY, hours=Decimal(hours))

    chain = MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=())
    terms = HourlyTerms(chain=chain)

    assert shift_pay(event, band, Decimal("0.05"), terms, _WHERE) == (
        Decimal(pay),
        Decimal(turns),
    )


def test_prorated_turn_can_use_a_salary_divisor() -> None:
    """Half of 5% of 2600 / 26 pays 2.50 without changing the turn count."""
    band = _turn_band(shift_divisor=26)
    event = NightShiftEvent(_DAY, shifts=1)
    chain = MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=())
    terms = HourlyTerms(chain=chain, turn_hours_share=Decimal("0.5"))

    assert shift_pay(event, band, Decimal("0.05"), terms, _WHERE) == (
        Decimal("2.50"),
        Decimal(1),
    )


def test_an_event_of_turns_alone_is_valid_and_needs_something() -> None:
    """Turns alone stand for the hours; nothing at all is rejected."""
    assert NightShiftEvent(_DAY, shifts=2).hours is None
    with pytest.raises(InvalidInputError, match="turns"):
        NightShiftEvent(_DAY)
    with pytest.raises(InvalidInputError, match="shifts"):
        HolidayWorkEvent(_DAY, shifts=0)


def test_the_shift_of_a_paid_day_off_has_no_turn() -> None:
    """Zero turns with the hours, for the shift event alone; not on their own."""
    assert ShiftWorkEvent(_DAY, hours=Decimal(8), shifts=0).shifts == 0
    with pytest.raises(InvalidInputError, match="turns"):
        ShiftWorkEvent(_DAY, shifts=0)
    with pytest.raises(InvalidInputError, match=">= 0"):
        ShiftWorkEvent(_DAY, hours=Decimal(8), shifts=-1)
    with pytest.raises(InvalidInputError, match=">= 1"):
        NightShiftEvent(_DAY, hours=Decimal(8), shifts=0)
