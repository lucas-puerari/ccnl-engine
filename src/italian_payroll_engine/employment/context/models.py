"""Employment context and temporal domain types for the period-first engine."""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date

from italian_payroll_engine.calendar.tax_year.rules import TaxYearBasis, TaxYearPolicy

__all__ = ["EffectiveDateContext", "TemporalContext"]


@dataclass(frozen=True)
class EffectiveDateContext:
    """Temporal context for one payroll period calculation.

    Attributes:
        period_start: First calendar day of the competence period.
        period_end: Last calendar day of the competence period.
        payment_date: Date on which the payslip is paid.
    """

    period_start: date
    period_end: date
    payment_date: date

    @classmethod
    def from_period(
        cls, year: int, month: int, payment_date: date
    ) -> EffectiveDateContext:
        """Build from competence year, month and payment date.

        Returns:
            An :class:`EffectiveDateContext` with start and end of the month.
        """
        _, last_day = calendar.monthrange(year, month)
        return cls(
            period_start=date(year, month, 1),
            period_end=date(year, month, last_day),
            payment_date=payment_date,
        )

    def contains(self, event_date: date) -> bool:
        """Return True when *event_date* falls within the competence period.

        Returns:
            True if period_start <= event_date <= period_end.
        """
        return self.period_start <= event_date <= self.period_end


@dataclass(frozen=True)
class TemporalContext:
    """Explicit temporal references for each payroll computation axis.

    Groups the three temporal reference points used in payroll computation,
    making the axis assignment named and auditable rather than implicit.

    Attributes:
        competence: First day of the competence period.  Used for CCNL
            time-series lookups (base salary, seniority, allowances).
        fiscal_year: Tax year of the run, attributed from the payment date
            by :class:`~italian_payroll_engine.calendar.tax_year.rules.TaxYearPolicy`.
            Selects the statutory rate tables (IRPEF brackets, INPS
            thresholds, fringe-benefit ceilings) and the year-to-date state.
        payment: Date on which the payslip is paid.  Used for withholding
            timing and trattamento integrativo proration.
        fiscal_year_basis: Rule that attributed ``fiscal_year``.
        pay_from: Day the pay is read on, when not ``competence``: that of a
            quattordicesima paid at the pay in force when it is paid.
    """

    competence: date
    fiscal_year: int
    payment: date
    fiscal_year_basis: TaxYearBasis = TaxYearBasis.CASH
    pay_from: date | None = None

    @property
    def pay(self) -> date:
        """Day the pay elements of the run are read on."""
        return self.pay_from or self.competence

    @classmethod
    def from_period(
        cls,
        year: int,
        month: int,
        payment_date: date,
        policy: TaxYearPolicy | None = None,
    ) -> TemporalContext:
        """Build from competence year, month and payment date.

        A payment before the first day of the competence period raises
        :class:`~italian_payroll_engine.errors.InvalidInputError`.

        Args:
            year: Competence year.
            month: Competence month (1-12).
            payment_date: Date on which the run is paid.
            policy: Tax year policy.  ``None`` uses :class:`TaxYearPolicy`.

        Returns:
            A :class:`TemporalContext` with ``competence`` set to the first
            day of the period and ``fiscal_year`` attributed by *policy*.
        """
        competence = date(year, month, 1)
        effective_policy = policy if policy is not None else TaxYearPolicy()
        attribution = effective_policy.attribute(competence, payment_date)
        return cls(
            competence=competence,
            fiscal_year=attribution.tax_year,
            payment=payment_date,
            fiscal_year_basis=attribution.basis,
        )
