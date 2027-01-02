"""Past absence settled on reinstatement, when a contract provides for it."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import require_date, require_decimal


@dataclass(frozen=True)
class ReinstatementBackpayEvent:
    """Fixed pay of days not worked, net of any indemnity already received.

    ``already_paid`` covers the entire span. If unknown, no sum is posted:
    paying the full wage could pay the same days twice. Where the agreement
    restores the thirteenth, include any amount of that thirteenth settled
    separately in ``already_paid``, along with any suspension indemnity.
    Only include the share attributable to this span, not ordinary accrual
    for time worked outside it. Agreements without a sourced opt-in are
    unchanged.
    """

    event_date: date
    first_day: date
    last_day: date
    already_paid: Decimal | None = None
    separate_tax_rate: Decimal | None = None
    unused_deductions: Decimal | None = None

    def __post_init__(self) -> None:
        """Reject reversed spans and negative or out-of-range caller amounts.

        Returns:
            None after validating the supplied fields.

        Raises:
            InvalidInputError: When the span or an amount is invalid.
        """
        for field in ("event_date", "first_day", "last_day"):
            require_date(getattr(self, field), field, feature="reinstatement_backpay")
        if self.last_day < self.first_day:
            msg = "last_day precedes first_day"
            raise InvalidInputError(msg, field="last_day")
        for field in ("already_paid", "unused_deductions"):
            require_decimal(
                getattr(self, field),
                field,
                minimum=Decimal(0),
                optional=True,
                feature="reinstatement_backpay",
            )
        require_decimal(
            self.separate_tax_rate,
            "separate_tax_rate",
            minimum=Decimal(0),
            maximum=Decimal(1),
            optional=True,
            feature="reinstatement_backpay",
        )
