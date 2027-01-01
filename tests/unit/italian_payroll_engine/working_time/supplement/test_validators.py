"""Validation shared by night, holiday and shift-work supplements."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.supplement.validators import check_supplement

_DAY = date(2026, 3, 19)
_NIGHT = ("NightShiftEvent", "night_shift")
_HOLIDAY = ("HolidayWorkEvent", "holiday_work")
_SHIFT = ("ShiftWorkEvent", "shift_work")
# Allow up to 24 hours and three turns per day in a 31-day month.
_MONTH_HOURS = Decimal(31 * 24)
_MONTH_TURNS = 31 * 3


@pytest.mark.parametrize(
    ("event", "amount", "hours", "shifts"),
    [
        pytest.param(_NIGHT, Decimal(0), None, None, id="zero-supplied-amount"),
        pytest.param(_NIGHT, None, _MONTH_HOURS, None, id="hours-at-month-limit"),
        pytest.param(_NIGHT, None, None, _MONTH_TURNS, id="turns-at-month-limit"),
        pytest.param(_SHIFT, None, Decimal(8), 0, id="paid-day-off-with-hours"),
    ],
)
def test_accepts_a_supplied_amount_or_a_basis_for_deriving_it(
    event: tuple[str, str],
    amount: Decimal | None,
    hours: Decimal | None,
    shifts: int | None,
) -> None:
    """The amount can be zero, and the monthly hours and turn caps are inclusive."""
    name, feature = event
    check_supplement(_DAY, amount, hours, name, feature, shifts=shifts)


@pytest.mark.parametrize(
    ("event", "overrides", "field", "message"),
    [
        pytest.param(_NIGHT, {"hours": Decimal(0)}, "hours", "> 0", id="zero-hours"),
        pytest.param(
            _NIGHT, {"hours": _MONTH_HOURS + 1}, "hours", "<= 744", id="excess-hours"
        ),
        pytest.param(
            _NIGHT, {"shifts": _MONTH_TURNS + 1}, "shifts", "<= 93", id="excess-turns"
        ),
        pytest.param(
            _NIGHT,
            {"amount": Decimal(-1)},
            "supplement_amount",
            ">= 0",
            id="negative-amount",
        ),
        pytest.param(
            _NIGHT, {"event_date": "bad"}, "event_date", "a date", id="night-date"
        ),
        pytest.param(
            _HOLIDAY, {"event_date": "bad"}, "event_date", "a date", id="holiday-date"
        ),
        pytest.param(
            _SHIFT, {"event_date": "bad"}, "event_date", "a date", id="shift-date"
        ),
        pytest.param(
            _HOLIDAY, {"shifts": 0}, "shifts", ">= 1", id="zero-holiday-turns"
        ),
        pytest.param(_NIGHT, {"shifts": 0}, "shifts", ">= 1", id="zero-night-turns"),
        pytest.param(
            _SHIFT, {"shifts": -1}, "shifts", ">= 0", id="negative-shift-turns"
        ),
        pytest.param(
            _NIGHT, {"service": " "}, "service", "a non-blank str", id="blank-service"
        ),
        pytest.param(_NIGHT, {"regular": 1}, "regular", "a bool", id="night-regular"),
        pytest.param(
            _HOLIDAY, {"regular": 1}, "regular", "a bool", id="holiday-regular"
        ),
        pytest.param(_SHIFT, {"regular": 1}, "regular", "a bool", id="shift-regular"),
        pytest.param(
            _NIGHT,
            {"third_shift_week": 1},
            "third_shift_week",
            "a bool",
            id="night-third-week",
        ),
        pytest.param(
            _HOLIDAY,
            {"third_shift_week": 1},
            "third_shift_week",
            "a bool",
            id="holiday-third-week",
        ),
        pytest.param(_NIGHT, {"hours": None}, "hours", "hours or turns", id="no-basis"),
        pytest.param(
            _SHIFT,
            {"hours": None, "shifts": 0},
            "hours",
            "hours or turns",
            id="zero-turns-alone",
        ),
    ],
)
def test_rejects_invalid_supplement_with_field_and_feature(
    event: tuple[str, str], overrides: dict[str, object], field: str, message: str
) -> None:
    """A rejection identifies the event field, its feature and what it needs."""
    name, feature = event
    arguments = {"event_date": _DAY, "amount": None, "hours": Decimal(8), **overrides}

    with pytest.raises(InvalidInputError) as raised:
        check_supplement(event=name, feature=feature, **arguments)

    assert raised.value.field == f"{name}.{field}"
    assert raised.value.feature == feature
    assert message in str(raised.value)
