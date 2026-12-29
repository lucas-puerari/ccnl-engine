"""An advance on the TFR the employer paid during the employment."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from italian_payroll_engine.validators import reject, require_date, require_decimal

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

__all__ = ["FEATURE", "TfrAdvanceEvent"]

#: Capability the advance is decided under: a payment of the same TFR.
FEATURE = "termination_tfr"


@dataclass(frozen=True, slots=True)
class TfrAdvanceEvent:
    """An advance on the accrued TFR, paid with the run (art. 2120 c.c.).

    The advance is paid whole: it enters no INPS base and no TFR base.  It
    is "detratta, a tutti gli effetti, dal trattamento di fine rapporto"
    (art. 2120 c. 9 c.c.): the state keeps it with the TFR of its year
    (:class:`~italian_payroll_engine.severance.provision.models.TfrQuotaYtd`), the
    settlement of that year takes it off
    (:mod:`~italian_payroll_engine.severance.advance.services`) and the revaluation
    counts it up to the day of its payment.  An employer that withholds tax
    taxes it apart (:mod:`~italian_payroll_engine.severance.advance.tax.rules`).

    Attributes:
        event_date: Day the advance was paid, in the month of the run.
        amount: Amount paid in EUR, above zero, with at most two decimals;
            ``None`` pays the quota the run accrues, where the CCNL has the
            TFR of a fixed-term worker of a seasonal activity paid with the
            month (``work_rules.monthly_tfr``).

    Raises:
        InvalidInputError: When ``event_date`` is not a date or ``amount`` is
            neither ``None`` nor an amount above zero in cents.
    """

    event_date: date
    amount: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        owner = "TfrAdvanceEvent"
        require_date(self.event_date, f"{owner}.event_date", feature=FEATURE)
        path = f"{owner}.amount"
        require_decimal(
            self.amount, path, feature=FEATURE, positive=True, optional=True
        )
        if self.amount is not None and self.amount != round(self.amount, 2):
            reject(
                path,
                "an amount with at most two decimals",
                self.amount,
                feature=FEATURE,
            )
