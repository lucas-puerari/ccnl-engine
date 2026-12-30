"""Defaults of the end of an employment (:class:`EmploymentPeriod`)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import (
    FactEnforcement,
    absence_is_fact,
    requires_fact,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["PERIOD_DEFAULTS"]

_REPORTED = FactEnforcement.REPORTED

#: Classification of each defaulted field of the end of an employment.
PERIOD_DEFAULTS: Mapping[str, FieldDefault] = {
    "EmploymentPeriod.ended_by": requires_fact(
        "termination_notice",
        "employment.employment_period.ended_by",
        _REPORTED,
        "an end of the employment whose cause is not stated: the notice "
        "indemnity and the NASpI contribution have a missing_fact ended_by "
        "blocker",
    ),
    "NoticeIndemnityEvent.withheld_from_worker": requires_fact(
        "termination_notice",
        "event.withheld_from_worker",
        _REPORTED,
        "a resignation without just cause and without the notice worked: "
        "the indemnity the worker owes has a missing_fact "
        "withheld_from_worker blocker",
    ),
    "NoticeIndemnityEvent.retirement_conditions_met": requires_fact(
        "termination_notice",
        "event.retirement_conditions_met",
        _REPORTED,
        "a resignation for just cause under a CCNL that pays months in addition "
        "to the notice: they are paid as to a worker who does not retire, with a "
        "provisional notice naming the fact",
    ),
    "NoticeIndemnityEvent.ownership_changed_on": absence_is_fact(
        "no change of ownership of the firm before the end of the employment"
    ),
    "NoticeIndemnityEvent.ended_by_employer": absence_is_fact(
        "the worker did not work the days left of the notice of a resignation"
    ),
    "NoticeIndemnityEvent.hours_worked_last_year": requires_fact(
        "termination_notice",
        "event.hours_worked_last_year",
        _REPORTED,
        "a dismissed intermittent worker under a CCNL that measures his notice "
        "on the hours of the last year (FISM): the notice indemnity has a "
        "missing_fact hours_worked_last_year blocker",
    ),
    "NoticeIndemnityEvent.maternity_leave_ended_on": absence_is_fact(
        "no maternity leave ended shortly before the dismissal"
    ),
    "NoticeIndemnityEvent.protected_resignation_certified": absence_is_fact(
        "no medical certificate came with the resignation (ABI art. 88 c. 3)"
    ),
    "NoticeIndemnityEvent.conventional_seniority_months": absence_is_fact(
        "no conventional seniority: the worker documented no title"
    ),
    "TerminationTFREvent.official_rate": requires_fact(
        "termination_tfr",
        "event.official_rate",
        _REPORTED,
        "a TFR paid past the term of the CCNL is paid without the interest of "
        "the delay, with a non-blocking official_rate notice",
    ),
    "EmploymentPeriod.just_cause": requires_fact(
        "termination_notice",
        "employment.employment_period.just_cause",
        _REPORTED,
        "a dismissal or a resignation whose just cause is not stated: the "
        "notice indemnity, and the NASpI contribution of a resignation, have "
        "a missing_fact just_cause blocker",
    ),
    "EmploymentPeriod.disciplinary_dismissal": requires_fact(
        "base_salary",
        "employment.employment_period.disciplinary_dismissal",
        _REPORTED,
        "a vested loyalty award on a dismissal whose disciplinary status is "
        "not stated: the dismissal twelfths have a missing_fact "
        "disciplinary_dismissal blocker",
    ),
    "EmploymentPeriod.permanent_incapacity": requires_fact(
        "base_salary",
        "employment.employment_period.permanent_incapacity",
        _REPORTED,
        "an end before a service award that settles its ratei on permanent "
        "incapacity, not by death: the ratei have a missing_fact "
        "permanent_incapacity blocker",
    ),
    "EmploymentPeriod.dismissal_ground": requires_fact(
        "termination_notice",
        "employment.employment_period.dismissal_ground",
        _REPORTED,
        "a dismissal under a CCNL that sets its notice by the ground (ABI, "
        "Federcasse): the notice indemnity has a missing_fact dismissal_ground "
        "blocker",
    ),
    "EmploymentPeriod.training_hours": requires_fact(
        "termination_notice",
        "employment.employment_period.training_hours",
        _REPORTED,
        "a resignation under a CCNL that lengthens its notice after the "
        "training the employer gave (CED, Chimica PMI): the notice has a "
        "missing_fact training_hours blocker",
    ),
    "EmploymentPeriod.recover_excess_ferie": requires_fact(
        "termination_residual_leave",
        "employment.employment_period.recover_excess_ferie",
        _REPORTED,
        "ferie taken beyond the accrual under a CCNL that lets the employer "
        "withhold them at the end (Autoscuole art. 22 c. 7): the run leaves "
        "the ferie out and has a missing_fact recover_excess_ferie blocker",
    ),
    "EmploymentPeriod.leave_cashout_eligible": absence_is_fact(
        "no declared qualifying termination circumstance for residual leave; "
        "a CCNL requiring eligibility pays nothing and reports the article"
    ),
    "EmploymentPeriod.naspi_case": requires_fact(
        "naspi_dismissal",
        "employment.employment_period.naspi_case",
        _REPORTED,
        "an end whose NASpI case is not stated: the contribution is read "
        "from the cause and the just cause alone, with a provisional "
        "naspi_dismissal_case_unknown issue",
    ),
}
