"""The notice not given at the end of an open-ended employment.

Pass the event to the run that pays the month of the last day of the
employment (``Employment.employment_period.ended_on``).  How the employment
ends is a fact of the employment (``EmploymentPeriod.ended_by`` and
``just_cause``): the employer owes the indemnity in place of the notice not
worked on a dismissal without just cause and on a death (art. 2118 c.c.),
on a resignation for just cause (art. 2119 c. 1).  A dismissal for just
cause and a mutual agreement owe none: the run records a nil decision.  No
notice is owed during a trial period (art. 2096 c.c.): an act received on
or before ``EmploymentPeriod.probation_until`` records a nil decision.  A
resignation without just cause makes the worker owe the indemnity: the
employer states whether it withholds it from the final pay
(``NoticeIndemnityEvent.withheld_from_worker``).
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import (
    require_bool,
    require_date,
    require_decimal,
    require_int,
)

if TYPE_CHECKING:
    from datetime import date

__all__ = [
    "NoticeIndemnityEvent",
    "employer_owes",
    "single_notice",
]

_NOTICE = "termination_notice"


@dataclass(frozen=True, slots=True)
class NoticeIndemnityEvent:
    """The act that ends the employment, for the notice it opens.

    The indemnity of a notice is paid once: a run whose opening state names
    the run that paid it (``PeriodState.termination``) refuses the event.

    Attributes:
        received_on: Day the act of dismissal or resignation was received,
            or the day of death; the notice runs from the day after.
        withheld_from_worker: On a resignation without just cause and
            without the notice worked, whether the employer withholds the
            indemnity the worker owes (art. 2118 c.c.) from the final pay;
            ``None`` when not stated.
        protected_resignation_certified: Whether the medical certificate for
            ABI art. 88 c. 3 was presented with the protected resignation.
        maternity_leave_ended_on: Last day of the compulsory maternity leave
            of a worker dismissed after it, for a CCNL that lengthens the
            notice then (Lavoro domestico art. 40 c. 2); ``None`` for none.
        conventional_seniority_months: Months a CCNL adds to the service for
            the notice of a dismissal, for merits of war (Commercio, Allegato
            6, art. 108 of 1994): the sum of the titles the worker documented
            and did not use before; ``None`` for none.
        ended_by_employer: On a resignation, whether the employer ended the
            employment before the notice was over by its own choice, not at
            the worker's request: the days left are then the employer's debt
            (Commercio art. 256, Turismo art. 189 c. 2); ``None`` reads the
            days left as not worked by the worker.
        hours_worked_last_year: Hours an intermittent worker worked in the
            year up to the dismissal, for a CCNL that measures his notice on
            them (FISM, Allegato 4 art. 13); ``None`` when not stated.
        retirement_conditions_met: Whether the worker resigning for just cause
            meets the contractual conditions for the retirement treatment;
            ``None`` when not certified.
        ownership_changed_on: Legal day the firm changed owner, for a CCNL
            that pays who resigns without notice soon after it (Unionchimica
            art. 49: the quadri, within 90 days) or doubles the notice of the
            employer (Portieri art. 143 c. 4: the property of the building, or
            the condominium formed on it, within a year); ``None`` for no change.

    Raises:
        InvalidInputError: When a day is not a date,
            ``withheld_from_worker`` or ``ended_by_employer`` is neither a
            bool nor ``None``, both are ``True``, the months are not a
            whole number from 0, the hours not a ``Decimal`` from 0 or the
            change of owner follows the act.
    """

    received_on: date
    withheld_from_worker: bool | None = None
    maternity_leave_ended_on: date | None = None
    protected_resignation_certified: bool = False
    conventional_seniority_months: int | None = None
    ended_by_employer: bool | None = None
    hours_worked_last_year: Decimal | None = None
    ownership_changed_on: date | None = None
    retirement_conditions_met: bool | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_date(
            self.received_on, "NoticeIndemnityEvent.received_on", feature=_NOTICE
        )
        require_bool(
            self.protected_resignation_certified,
            "NoticeIndemnityEvent.protected_resignation_certified",
            feature=_NOTICE,
        )
        if self.withheld_from_worker is not None:
            require_bool(
                self.withheld_from_worker,
                "NoticeIndemnityEvent.withheld_from_worker",
                feature=_NOTICE,
            )
        if self.ended_by_employer is not None:
            require_bool(
                self.ended_by_employer,
                "NoticeIndemnityEvent.ended_by_employer",
                feature=_NOTICE,
            )
        if self.ended_by_employer and self.withheld_from_worker:
            msg = (
                "NoticeIndemnityEvent: a worker whose notice the employer ended "
                "early (ended_by_employer) owes no indemnity to withhold "
                "(withheld_from_worker)"
            )
            raise InvalidInputError(
                msg, field="NoticeIndemnityEvent.withheld_from_worker", feature=_NOTICE
            )
        if self.maternity_leave_ended_on is not None:
            require_date(
                self.maternity_leave_ended_on,
                "NoticeIndemnityEvent.maternity_leave_ended_on",
                feature=_NOTICE,
            )
        if self.conventional_seniority_months is not None:
            require_int(
                self.conventional_seniority_months,
                "NoticeIndemnityEvent.conventional_seniority_months",
                feature=_NOTICE,
                minimum=0,
            )
        require_decimal(
            self.hours_worked_last_year,
            "NoticeIndemnityEvent.hours_worked_last_year",
            feature=_NOTICE,
            minimum=Decimal(0),
            optional=True,
        )
        if self.retirement_conditions_met is not None:
            require_bool(
                self.retirement_conditions_met,
                "NoticeIndemnityEvent.retirement_conditions_met",
                feature=_NOTICE,
            )
        changed = self.ownership_changed_on
        if changed is not None:
            field = "NoticeIndemnityEvent.ownership_changed_on"
            require_date(changed, field, feature=_NOTICE)
            if changed > self.received_on:
                msg = f"{field} must not follow received_on"
                raise InvalidInputError(msg, field=field, feature=_NOTICE)

    @property
    def event_date(self) -> date:
        """Day the act was received."""
        return self.received_on


def employer_owes(cause: TerminationCause, just_cause: bool | None) -> bool:
    """Return whether the employer owes the indemnity of the notice not given.

    Returns:
        ``True`` on a dismissal without just cause, a resignation for just
        cause (art. 2119 c. 1 c.c.) or a death (art. 2118 c. 3).
    """
    if cause is TerminationCause.DISMISSAL:
        return just_cause is False
    if cause is TerminationCause.RESIGNATION:
        return just_cause is True
    return cause is TerminationCause.DEATH


def single_notice(events: tuple[object, ...]) -> None:
    """Refuse a run that states the notice of its termination more than once.

    One termination has one notice: two :class:`NoticeIndemnityEvent`, even
    copies of the same act, would book the indemnity twice.

    Raises:
        InvalidInputError: When ``events`` holds more than one notice.
    """
    notices = [e for e in events if isinstance(e, NoticeIndemnityEvent)]
    if len(notices) > 1:
        msg = (
            f"PeriodFacts.events holds {len(notices)} NoticeIndemnityEvent: a "
            "termination has one notice, state it once"
        )
        raise InvalidInputError(msg, field="PeriodFacts.events", feature=_NOTICE)
