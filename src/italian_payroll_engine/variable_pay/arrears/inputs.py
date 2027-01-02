"""The arrears of a contract renewal, taxed by the year they refer to."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.validators import (
    require_bool,
    require_decimal,
    require_instance,
)
from italian_payroll_engine.variable_pay.inputs import check_amount

if TYPE_CHECKING:
    from datetime import date

__all__ = ["ArrearsEvent"]

_ZERO = Decimal(0)
_ONE = Decimal(1)


@dataclass(frozen=True)
class ArrearsEvent:
    """Contract renewal arrears, taxed by the year they refer to.

    Arrears of a tax year earlier than the run are taxed separately (art. 17
    c. 1 lett. b TUIR; art. 19 c. 1 lett. b D.Lgs. 117/2026 from 2027) at
    :attr:`separate_tax_rate`; arrears of the tax year
    of the run are ordinary income of the run and the rate is not used.

    Attributes:
        event_date: Date the arrears are attributed to.
        amount: Gross arrears or recovery magnitude in EUR. Must be >= 0.
        separate_tax_rate: Rate of the separate taxation: the rate on half
            the income of the two years before the year of receipt (art. 21
            c. 1 TUIR; art. 23 c. 1 D.Lgs. 117/2026 from 2027), in [0, 1].
            ``None``: the engine computes it from
            ``PriorYearTaxFacts.net_income_biennio``.
        reference_period: The competence period the arrears refer to.  An
            earlier tax year selects the separate taxation, the tax year of
            the run the ordinary one, a later year is rejected.  ``None``
            leaves the taxation undetermined: the run taxes the arrears
            separately as a simulation, with a ``missing_fact`` blocker.
        unused_deductions: The deductions of art. 12 and art. 13 cc. 1-2
            TUIR not used in the years the arrears refer to, which reduce
            the separate tax (art. 21 c. 4 TUIR), from the worker's
            declaration of those used.  ``None`` reduces nothing.
        on_termination: Whether the sum is paid once because of the end of
            the employment (art. 17 c. 1 lett. a TUIR: Federturismo
            Allegato 9, the ratei of the premio di anzianità): taxed
            separately at the TFR rate (art. 19 c. 2), whatever year it
            refers to, and in the INPS base. Use :attr:`separate_tax_rate`
            if supplied, otherwise the rate of the TFR settled in the run.
        in_tfr_base: Whether the sum enters the TFR base of the run, as the
            pay it settles did or would have (art. 2120 c. 2 c.c.: every sum
            "corrisposte in dipendenza del rapporto di lavoro, a titolo non
            occasionale", unless the CCNL says otherwise).  ``False`` for
            the arrears of an item the CCNL leaves out of it (overtime, a
            travel allowance, an una tantum); state two events for a sum of
            both.
        recover_overpayment: Reverse ordinary gross pay from an earlier
            month of the same tax year. State only the reconciled amount
            already paid, not a deduction for current absences. This does
            not amend the original payslip or settle prior-tax-year pay.
    """

    event_date: date
    amount: Decimal
    separate_tax_rate: Decimal | None = None
    reference_period: PeriodId | None = None
    unused_deductions: Decimal | None = None
    on_termination: bool = False
    in_tfr_base: bool = True
    recover_overpayment: bool = False

    def __post_init__(self) -> None:  # noqa: D105
        check_amount(self.event_date, self.amount, "ArrearsEvent", "arrears")
        require_decimal(
            self.separate_tax_rate,
            "ArrearsEvent.separate_tax_rate",
            feature="arrears",
            minimum=_ZERO,
            maximum=_ONE,
            optional=True,
        )
        require_decimal(
            self.unused_deductions,
            "ArrearsEvent.unused_deductions",
            feature="arrears",
            minimum=_ZERO,
            optional=True,
        )
        require_instance(
            self.reference_period,
            PeriodId,
            "ArrearsEvent.reference_period",
            feature="arrears",
            optional=True,
        )
        require_bool(
            self.on_termination, "ArrearsEvent.on_termination", feature="arrears"
        )
        require_bool(self.in_tfr_base, "ArrearsEvent.in_tfr_base", feature="arrears")
        require_bool(
            self.recover_overpayment,
            "ArrearsEvent.recover_overpayment",
            feature="arrears",
        )
