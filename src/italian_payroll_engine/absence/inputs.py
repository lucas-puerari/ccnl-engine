"""Absence and sick-leave events."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import (
    require_bool,
    require_code,
    require_date,
    require_decimal,
    require_int,
)

if TYPE_CHECKING:
    from datetime import date

_ZERO = Decimal(0)

__all__ = [
    "DISCIPLINARY_SUSPENSION",
    "IMPUTABLE_ABSENCE",
    "MISCONDUCT_REASONS",
    "UNJUSTIFIED_ABSENCE",
    "AbsenceEvent",
    "SickLeaveEvent",
]


#: Reason of an absence that is a disciplinary suspension.
DISCIPLINARY_SUSPENSION = "disciplinary_suspension"
#: Reason of an absence the worker has not justified.
UNJUSTIFIED_ABSENCE = "unjustified_absence"
#: Reason of an absence of another cause imputable to the worker.
IMPUTABLE_ABSENCE = "imputable_to_worker"
#: The absences the worker's own conduct brings about: none is a leave.
MISCONDUCT_REASONS = frozenset((
    DISCIPLINARY_SUSPENSION,
    UNJUSTIFIED_ABSENCE,
    IMPUTABLE_ABSENCE,
))


@dataclass(frozen=True)
class AbsenceEvent:
    """Unpaid absence: deducted via EMPLOYEE_DEDUCTIONS; reduces INPS and TFR base.

    Attributes:
        event_date: Start date (or sole date) of the absence.
        hours: Number of absent hours.  Must be > 0.
        hourly_rate: Rate at which the pay is deducted in EUR, at least 0;
            reported as caller-supplied.  ``None`` (the default) derives the
            deduction from the CCNL when it is sourced: ``working_days`` at
            the daily quota of a CCNL with a daily divisor, ``hours`` without
            them at its hourly quota, the hours of one date up to its daily
            quota, or over the hours of the month of a ``by_month_hours``
            CCNL; otherwise the run is rejected.  A month without any work or
            pay needs none (``no_pay_due``).  An amount stated here is never
            limited: above the pay of the run it is rejected.
        end_date: Last day of the absence range. ``None`` for single-day
            absences where ``event_date`` is both start and end. If the range
            straddles the end of employment, only its employed part counts:
            spread the hours over the work schedule (or the contractual
            payable days when unstated) and the working days over the
            contractual payable days. An absence starting after employment
            ended is invalid.
            When set must be >= ``event_date``.
        suspends_accrual: ``True`` when the absence suspends the
            employment, so its calendar days do not accrue tredicesima and
            quattordicesima ratei (for example aspettativa non retribuita,
            or the congedo for serious family reasons of art. 4 c. 2
            L. 53/2000); ``False`` when its days accrue the ratei.  The
            caller states it: the engine does not decide which absences
            suspend accrual under the CCNL.  ``None`` means not known: the
            days count as accruing, and a rateo they could change has a
            ``missing_fact`` blocker, unless the CCNL names the ``reason`` as
            out of the seniority.
            A CCNL that takes the periods without pay off the
            extra months (``parameters.accrual_rule.unpaid_periods_deducted``,
            Turismo art. 160 c. 3) decides by itself: the days absent whole
            accrue none, whatever is stated here; an absence worth a day or
            more that does not fill its days is still asked.
        no_pay_due: ``True`` when no pay at all is due for every calendar
            day of the absence (aspettativa senza assegni): the days leave
            the days of the art. 13 TUIR deductions (AdE circ. 15/E/2007 par.
            1.5.1: "vanno sottratti i giorni per i quali non spetta alcuna
            retribuzione").  ``False`` for a strike, an absence of hours or
            one whose days stay paid in part, which reduce nothing ("nessuna
            riduzione [...] in caso di giornate di sciopero").  ``None`` means
            not known: the days stay counted and a withholding run has a
            ``missing_fact`` blocker.  Absences with ``True`` and no
            ``hourly_rate`` that together cover every payable day of the
            employed month deduct the whole pay of the month, whatever their hours,
            ``working_days`` and the divisor of the CCNL.
        working_days: Whole working days of the absence, at least 1 and at
            most its calendar days; a CCNL with a daily divisor (``by_26``)
            deducts each at its daily quota.  They are the days that divisor
            counts: Mondays to Saturdays for ``by_26`` and ``by_25``, so a
            whole week is six also for a worker on five days (Commercio art.
            162 and FIPE art. 134 count it so for the ferie), Mondays to
            Fridays for ``by_22``.  Five days for a week of a ``by_26`` CCNL
            have a notice and are deducted as stated. With an independent
            unpaid-day clause, give the actual missed working days and their
            total scheduled hours. ``None`` for an absence of hours.
        reason: Why the worker is absent, when the CCNL names absences of
            that reason (``AbsenceRules.reasons``): paid in part, e.g.
            ``child_sickness``, the deduction is the pay less that share; out
            of the seniority, e.g. ``drug_rehabilitation``, the days suspend
            the accrual; taken off a smaller pay, e.g. ``strike``.  The run
            where such an unpaid leave ends asks for
            ``Employment.seniority`` without it; a leave that ends on the
            last day of a month gives no such notice, since it may go on and
            the state keeps no absence for the next run to see.
            :data:`DISCIPLINARY_SUSPENSION` for a suspension as a sanction,
            :data:`UNJUSTIFIED_ABSENCE` and :data:`IMPUTABLE_ABSENCE`: a CCNL
            may owe no holiday pay in them.  ``None`` for an unpaid absence of
            a reason not stated.
        child_born_on: Birth of the sick child, for a public employee: the
            agreements pay the leave up to a birthday.  ``None`` for any other
            absence, not known for the sickness of a child.
        child_paid_days_before: Calendar days of the year of that child the
            administrations of the two parents already paid for its sickness,
            read with ``child_born_on``; working days where the agreement counts
            those (Forze di polizia), which needs ``working_days`` too.
        ria_monthly: Individual seniority salary payable whole during a named
            suspension, if known. State the monthly amount, not the daily share.
            None means it is unknown; the engine pays the certain table share
            and reports the missing amount.
        contract_month_hours: Hours in the worker's entire contractual month
            before absences, including paid hours, when the unpaid-day clause
            divides by that schedule. State a separate event for each month.
            ``None`` means unknown.
        listed_annual_pay: Annual amount of only the earnings listed in the
            unpaid-day clause, before the clause's fraction is applied.
            ``None`` means unknown.
    """

    event_date: date
    hours: Decimal
    hourly_rate: Decimal | None = None
    end_date: date | None = None
    suspends_accrual: bool | None = None
    no_pay_due: bool | None = None
    working_days: int | None = None
    reason: str | None = None
    child_born_on: date | None = None
    child_paid_days_before: int | None = None
    ria_monthly: Decimal | None = None
    contract_month_hours: Decimal | None = None
    listed_annual_pay: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        feature = "absence"
        require_code(self.reason, "AbsenceEvent.reason", feature=feature, optional=True)
        require_date(self.event_date, "AbsenceEvent.event_date", feature=feature)
        require_decimal(
            self.hours, "AbsenceEvent.hours", feature=feature, positive=True
        )
        require_decimal(
            self.hourly_rate,
            "AbsenceEvent.hourly_rate",
            feature=feature,
            minimum=Decimal(0),
            optional=True,
        )
        require_date(
            self.end_date, "AbsenceEvent.end_date", feature=feature, optional=True
        )
        require_decimal(
            self.ria_monthly,
            "AbsenceEvent.ria_monthly",
            feature=feature,
            minimum=_ZERO,
            optional=True,
        )
        for name in ("contract_month_hours", "listed_annual_pay"):
            require_decimal(
                getattr(self, name),
                f"AbsenceEvent.{name}",
                feature=feature,
                positive=True,
                optional=True,
            )
        if (
            self.contract_month_hours is not None
            and self.end_date is not None
            and self.event_date.replace(day=1) != self.end_date.replace(day=1)
        ):
            msg = "State each month's absence with contractual hours separately"
            raise InvalidInputError(
                msg, field="AbsenceEvent.contract_month_hours", feature=feature
            )
        self._check_child(feature)
        for name in ("suspends_accrual", "no_pay_due"):
            if getattr(self, name) is not None:
                require_bool(
                    getattr(self, name), f"AbsenceEvent.{name}", feature=feature
                )
        if self.end_date is not None and self.end_date < self.event_date:
            msg = (
                f"AbsenceEvent.end_date ({self.end_date}) must be "
                f">= event_date ({self.event_date})"
            )
            raise InvalidInputError(msg, field="AbsenceEvent.end_date", feature=feature)
        if self.working_days is not None:
            require_int(
                self.working_days,
                "AbsenceEvent.working_days",
                feature=feature,
                minimum=1,
                maximum=len(self.days),
            )

    def _check_child(self, feature: str) -> None:
        name = "AbsenceEvent.child_born_on"
        require_date(self.child_born_on, name, feature=feature, optional=True)
        if self.child_born_on is not None and self.child_born_on > self.event_date:
            msg = f"{name} must not follow event_date"
            raise InvalidInputError(msg, field=name, feature=feature)
        if self.child_paid_days_before is not None:
            name = "AbsenceEvent.child_paid_days_before"
            require_int(self.child_paid_days_before, name, feature=feature, minimum=0)

    @property
    def days(self) -> tuple[date, ...]:
        """Calendar days of the absence, first to last."""
        last = self.end_date or self.event_date
        count = (last - self.event_date).days + 1
        return tuple(self.event_date + timedelta(days=n) for n in range(count))


@dataclass(frozen=True)
class SickLeaveEvent:
    """Sick pay amount set by the caller: an explicit, never payable override.

    The engine computes sickness from a
    :class:`~italian_payroll_engine.sickness.models.SicknessEpisode`.  This
    event overrides that computation with an employer-paid amount the
    caller computed; the run records a caller-supplied decision for the
    ``sickness`` capability, so its result is not payable.  The amount is
    subject to INPS and IRPEF but not TFR accrual.

    The engine deducts the carenza (waiting-period) portion from *amount*:
    ``net = amount - (amount / sick_days * waiting_period_days)``.

    Attributes:
        event_date: First day of the sick-leave period.
        amount: Total employer-liable sick-leave gross in EUR, before carenza
            deduction.
        sick_days: Total working days of the sick-leave spell.  Must be >= 1.
            Used to compute the daily rate for the carenza deduction.
            Defaults to 1.
        waiting_period_days: Number of carenza days (waiting period) at the
            start of the sick-leave period.  Must not exceed sick_days.
            Defaults to 0 (no carenza).
    """

    event_date: date
    amount: Decimal
    sick_days: int = 1
    waiting_period_days: int = 0

    def __post_init__(self) -> None:  # noqa: D105
        feature = "sick_leave"
        require_date(self.event_date, "SickLeaveEvent.event_date", feature=feature)
        require_decimal(
            self.amount, "SickLeaveEvent.amount", feature=feature, minimum=_ZERO
        )
        require_int(
            self.sick_days, "SickLeaveEvent.sick_days", feature=feature, minimum=1
        )
        require_int(
            self.waiting_period_days,
            "SickLeaveEvent.waiting_period_days",
            feature=feature,
            minimum=0,
        )
        if self.waiting_period_days > self.sick_days:
            msg = (
                f"SickLeaveEvent.waiting_period_days ({self.waiting_period_days}) "
                f"must not exceed sick_days ({self.sick_days})"
            )
            raise InvalidInputError(
                msg, field="SickLeaveEvent.waiting_period_days", feature=feature
            )
