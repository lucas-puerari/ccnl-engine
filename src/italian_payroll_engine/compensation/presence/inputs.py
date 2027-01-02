"""Validation of counted presence days on payroll requests."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import reject, require_decimal, require_str

_LONGEST_MONTH = 31


def _valid_day(day: object) -> bool:
    """Tell a pair of desk hours and scheduled hours from anything else.

    Returns:
        Whether the hours at the desk are within the positive hours of the day.
    """
    if not isinstance(day, tuple) or len(day) != 2:
        return False
    hours, duration = day
    return (
        isinstance(hours, Decimal)
        and isinstance(duration, Decimal)
        and hours.is_finite()
        and duration.is_finite()
        and 0 <= hours <= duration
        and duration > 0
    )


def validate_duty_days(
    days: tuple[tuple[Decimal, Decimal], ...] | None, *, owner: str
) -> None:
    """Reject impossible employer-certified daily cash-desk durations.

    Raises:
        InvalidInputError: When a day has nonpositive hours or an invalid duration.
    """
    if days is None:
        return
    if (
        not isinstance(days, tuple)
        or len(days) > _LONGEST_MONTH
        or not all(_valid_day(day) for day in days)
    ):
        msg = f"{owner}.cash_duty_days must contain at most 31 valid daily durations"
        raise InvalidInputError(
            msg,
            field=f"{owner}.cash_duty_days",
            feature="presence_allowances",
        )


def validate_qualifying_days(days: object, *, owner: str) -> None:
    """Check the employer-certified monthly share for each allowance code."""
    if days is None:
        return
    path, feature = f"{owner}.qualifying_presence_days", "presence_allowances"
    if not isinstance(days, Mapping):
        reject(
            path,
            "a mapping of allowance codes to qualifying days",
            days,
            feature=feature,
        )
    for code, count in days.items():
        require_str(code, path, feature=feature)
        require_decimal(
            count,
            f"{path}.{code}",
            feature=feature,
            minimum=Decimal(0),
            maximum=Decimal(_LONGEST_MONTH),
        )


def validate_presence_days(
    work_days: int | None,
    site_days: int | None,
    *,
    owner: str,
    eligible_days: int | None = None,
) -> None:
    """Check nonnegative days and that site days are a subset of work days.

    Raises:
        InvalidInputError: On a non-integer, a count outside 0..31, or a
            site count greater than the corresponding work count.
    """
    for name, value in (
        ("presence_days", work_days),
        ("site_presence_days", site_days),
        ("allowance_eligible_days", eligible_days),
    ):
        if value is not None and (type(value) is not int or not 0 <= value <= 31):
            msg = f"{owner}.{name} must be between 0 and 31"
            raise InvalidInputError(
                msg, field=f"{owner}.{name}", feature="period_facts"
            )
    if work_days is not None and site_days is not None and site_days > work_days:
        msg = f"{owner}.site_presence_days cannot exceed presence_days"
        raise InvalidInputError(
            msg, field=f"{owner}.site_presence_days", feature="period_facts"
        )
