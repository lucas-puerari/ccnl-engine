"""What a home worker earned in a run, as the caller states it."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ccnl_engine.validators import require_decimal

__all__ = ["HomeWorkFacts"]

_FEATURE = "base_salary"


@dataclass(frozen=True)
class HomeWorkFacts:
    """The work a home worker handed back in the month.

    Attributes:
        tariff_pay: Gross pay of that work by the piecework tariffs agreed for
            the area or the firm, without the percentages the CCNL adds; zero
            for a month without work.
        measured_hours: Hours the measured times of the tariffs give that
            work, not the hours the worker took.  A CCNL with a minimum gain
            compares the tariffs with them; ``None`` is unknown: the run then
            has a ``missing_fact`` blocker, unless it pays no tariff.
        tariff_minutes: Measured minutes not already included in tariff_pay.
        piecework_share: Agreed piecework percentage for tariff_minutes.
        daily_ancillary: Daily ancillary amount applied to tariff_minutes / 480.
        night_hours: Indispensable night hours not also in holiday_hours.
        holiday_hours: Indispensable holiday hours not also in night_hours.

    Raises:
        InvalidInputError: When a field is not a ``Decimal`` of at least zero.
    """

    tariff_pay: Decimal
    measured_hours: Decimal | None = None
    tariff_minutes: Decimal | None = None
    piecework_share: Decimal | None = None
    daily_ancillary: Decimal | None = None
    night_hours: Decimal | None = None
    holiday_hours: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        for name, optional in (
            ("tariff_pay", False),
            ("measured_hours", True),
            ("tariff_minutes", True),
            ("piecework_share", self.tariff_minutes is None),
            ("daily_ancillary", True),
            ("night_hours", True),
            ("holiday_hours", True),
        ):
            require_decimal(
                getattr(self, name),
                f"HomeWorkFacts.{name}",
                feature=_FEATURE,
                minimum=Decimal(0),
                optional=optional,
            )
