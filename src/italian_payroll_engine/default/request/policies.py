"""Defaults of the request and plan types exported at the package root."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import (
    FactEnforcement,
    absence_is_fact,
    requires_fact,
)
from italian_payroll_engine.default.request.apprentice.policies import (
    APPRENTICE_DEFAULTS,
)
from italian_payroll_engine.default.request.period_facts.policies import (
    PERIOD_FACT_DEFAULTS,
)
from italian_payroll_engine.default.request.role.policies import ROLE_DEFAULTS
from italian_payroll_engine.default.request.seniority.policies import SENIORITY_DEFAULTS
from italian_payroll_engine.default.request.week.policies import WEEK_DEFAULTS

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["REQUEST_DEFAULTS"]

_REQUIREMENT = FactEnforcement.REQUIREMENT
_REPORTED = FactEnforcement.REPORTED
_PENDING = FactEnforcement.PENDING

_CONTAINER = absence_is_fact("an empty container: its fields are classified")
_CURRENT_YEAR = requires_fact(
    "family_deductions",
    "current_year",
    _REPORTED,
    "unknown income beyond this employment: with a dependant that gives right "
    "to a deduction, or a somma esente due on this employment alone, the run "
    "has a missing_fact current_year blocker; the INPS base of other "
    "employments stays unknown unless the opening state states it",
)
_UNION_DUES = requires_fact(
    "union_dues", "union_dues_amount", _REPORTED, "amount of the delegation not stated"
)
_OPENING_STATE = requires_fact(
    "irpef",
    "opening_state",
    _REPORTED,
    "the zero state, a fact only for the first run of an employment whose "
    "start is stated: a later run, or one of an employment whose start is "
    "not stated, has a missing_fact opening_state blocker",
)

_FIRST_RUN = absence_is_fact(
    "the first run of its kind in the month; only a second or later "
    "adjustment of the same month has another number"
)

#: Classification of each defaulted field of the root request types.
REQUEST_DEFAULTS: Mapping[str, FieldDefault] = {
    **APPRENTICE_DEFAULTS,
    "PeriodInput.facts": _CONTAINER,
    "PeriodInput.prior_year": _CONTAINER,
    "PeriodInput.current_year": _CURRENT_YEAR,
    "PeriodInput.opening_state": _OPENING_STATE,
    "PeriodInput.planned_payments": absence_is_fact(
        "the standard runs of the CCNL calendar follow this run; another "
        "calendar is a fact the caller states"
    ),
    "CompetenceYearPlan.prior_year": _CONTAINER,
    "CompetenceYearPlan.current_year": _CURRENT_YEAR,
    "CompetenceYearPlan.periods": absence_is_fact("every run takes default_facts"),
    "CompetenceYearPlan.employment_changes": absence_is_fact("same terms all year"),
    "EmploymentChange.level_code": absence_is_fact("the level is kept"),
    "EmploymentChange.weekly_hours": absence_is_fact("the hours are kept"),
    "EmploymentChange.category": absence_is_fact("the category is kept"),
    "CompetenceYearPlan.default_facts": _CONTAINER,
    "CompetenceYearPlan.calendar_override": absence_is_fact(
        "the standard calendar of the CCNL applies"
    ),
    "ExtraMonthSchedule.accrual_window_start_month": absence_is_fact(
        "January to December, the window of a December payment: an override "
        "with another payment month is refused without its own start"
    ),
    "ExtraMonthSchedule.max_fraction": absence_is_fact(
        "a full extra month: an override that only moves the payment is refused "
        "when the CCNL grants less"
    ),
    "CompetenceYearPlan.payment_day": absence_is_fact(
        "each run is paid within its own month, so in the tax year of the month"
    ),
    "CompetenceYearPlan.payment_dates": absence_is_fact(
        "each run is paid on payment_day of its own month, a quattordicesima "
        "on the day its CCNL fixes"
    ),
    "CompetenceYearPlan.opening_state": _OPENING_STATE,
    "PayrollRun.sequence": _FIRST_RUN,
    "PayrollRunId.sequence": _FIRST_RUN,
    "TaxYearPlan.opening_state": _OPENING_STATE,
    "TaxYearPlan.current_year": _CURRENT_YEAR,
    "Employment.category": requires_fact(
        "worker_category",
        "employment.category",
        _REPORTED,
        "the category the level fixes; a level that leaves it open raises "
        "when the seniority differs by category, takes the general employer "
        "rate with an employer_rate_category_assumed blocker when the INPS "
        "rates differ by category, and has a missing_fact category blocker "
        "when its sector excludes a category from the INPS minimum base and "
        "the pay is below it",
    ),
    "Employment.employment_period": requires_fact(
        "base_salary",
        "employment.employment_period",
        _PENDING,
        "an employment whose start is not stated: a full month and full "
        "ratei without a blocker, even for a hire or a termination within the "
        "month; a run after the first has a missing_fact opening_state blocker "
        "unless its opening state is stated; a service a fund or a sickness asks "
        "is named by pension_fund_service_unknown or sickness_service_unknown, "
        "an allowance of the staff in service on a day (FISM art. 46) by "
        "allowance_hire_date_unknown, an elemento perequativo by "
        "equalisation_service_unknown, a passage of level by service by "
        "level_passage_hire_date_unknown",
    ),
    "Employment.weekly_hours": requires_fact(
        "base_salary",
        "employment.weekly_hours",
        _REPORTED,
        "full time, without a blocker; a domestic CCNL raises "
        "MissingRequiredFactError without it, and a notice set by the "
        "weekly hours has a missing_fact weekly_hours blocker",
    ),
    "Employment.full_time_weekly_hours": requires_fact(
        "base_salary",
        "employment.full_time_weekly_hours",
        _REPORTED,
        "unknown full time: with weekly_hours stated the part-time fraction is "
        "undetermined and the run has a missing_fact full_time_weekly_hours "
        "blocker, except on the hourly-paid domestic CCNL, whose 40 hours "
        "the run takes; without weekly_hours the INAIL daily base takes the week "
        "of the CCNL, else 40 hours, and an hour a full_time_week_default notice",
    ),
    "Employment.qualifying_shifts": requires_fact(
        "leave",
        "employment.qualifying_shifts",
        _PENDING,
        "unknown rotation: PAR hours of a 15-shift rotation leave the balance "
        "inexact where the clause can grant them, and hours paid with the "
        "thirteenth wait for the rotation and the sub-sector",
    ),
    "Employment.legacy_pay_element": requires_fact(
        "base_salary",
        "employment.legacy_pay_element",
        _REPORTED,
        "unknown: a worker hired by the day of the clause is taken to keep the "
        "element, and a recognised seniority alone that reaches back to it has a "
        "missing_fact legacy_pay_element blocker",
    ),
    **WEEK_DEFAULTS,
    "Employment.individual_elements": absence_is_fact("no element above the minimo"),
    "Employment.personal_withholdings": absence_is_fact("no order notified"),
    "Employment.union_dues_from": absence_is_fact("no union delegation signed"),
    "Employment.union_dues_amount": _UNION_DUES,
    "Employment.tax_returns": absence_is_fact("no 730-4 statement received"),
    "Form730Settlement.installments": absence_is_fact(
        "the worker asked for no installments: the balances are settled at once"
    ),
    "Employment.impatriati": absence_is_fact("no impatriati regime requested"),
    "ImpatriatiRegime.minor_child": requires_fact(
        "irpef",
        "employment.impatriati.minor_child",
        FactEnforcement.REPORTED,
        "50% of the income taxable, with an incomplete "
        "impatriati_minor_child_unknown issue",
    ),
    "IndividualElement.absorbable": absence_is_fact("not absorbed by increases"),
    "IndividualElement.as_of": absence_is_fact("read only when absorbed"),
    "IndividualElement.steps_only": absence_is_fact("use the ordinary absorption rule"),
    "IndividualElement.extra_months": absence_is_fact("paid on the extra months"),
    "IndividualElement.tfr_relevant": absence_is_fact("in the TFR base"),
    "SeniorityFact.earned": requires_fact(
        "seniority",
        "seniority.earned",
        _REPORTED,
        "the table prices every increment; the staff whose matured increments "
        "a CCNL froze has a missing_fact earned blocker",
    ),
    "SeniorityFact.promotion": absence_is_fact("no promotion since the last increment"),
    "Permanent.entry_pay": absence_is_fact("the pay of the level, no entry pay"),
    "Employment.elastic_clause_allowance": absence_is_fact(
        "no allowance agreed: the premiums of the flexible and elastic clauses"
    ),
    "SeniorityFact.birth_date": requires_fact(
        "seniority",
        "seniority.birth_date",
        _PENDING,
        "an adult hire: on a CCNL that counts the increments from an age the "
        "service counts from the start, without a blocker",
    ),
    "EmploymentPeriod.uninterrupted_service_started_on": requires_fact(
        "base_salary",
        "employment_period.uninterrupted_service_started_on",
        _PENDING,
        "the hire date stands for uninterrupted actual service when no separate "
        "start is supplied; conventional seniority and breaks are not inferred",
    ),
    "EmploymentPeriod.probation_until": requires_fact(
        "contractual_funds",
        "employment_period.probation_until",
        _REPORTED,
        "no probation: a fund that leaves it out is charged from the hire, a "
        "sickness treatment paid after it is paid (sickness_probation_unknown, "
        "asked within the six months of D.Lgs. 104/2022 art. 7), and so is "
        "a work injury (injury_probation_unknown)",
    ),
    **SENIORITY_DEFAULTS,
    "Employment.level_started_on": requires_fact(
        "base_salary",
        "employment.level_started_on",
        _REPORTED,
        "an entry-level transition needs the level entry date; missing in "
        "Confetra 6J before 2026, the pay is provisional and blocked; "
        "an allowance gated on months in the level also needs this date: "
        "without it the allowance is omitted and the run has a missing_fact "
        "level_started_on blocker",
    ),
    "Employment.seniority": requires_fact(
        "seniority",
        "employment.seniority",
        _REPORTED,
        "unknown recognised seniority: a missing_fact seniority blocker",
    ),
    **ROLE_DEFAULTS,
    "Employment.contribution_history": requires_fact(
        "inps_employee",
        "employment.contribution_history",
        _REPORTED,
        "unknown first enrolment: a run whose base crosses the IVS massimale "
        "has a missing_fact contribution_history blocker, and so has a member of "
        "a fund with a rate for workers insured before 1996 (Fondenergia)",
    ),
    "Employment.private_nurse_overtime": absence_is_fact(
        "no claim for the private nurses' substitute tax: overtime is ordinary, "
        "with a non-blocking notice at levels that can include nurses"
    ),
    "Employment.sector": requires_fact(
        "rinnovo_substitute_tax",
        "employment.sector",
        _REPORTED,
        "unknown sector: the renewal regime of the private sector is "
        "undetermined, with a blocker",
    ),
    "Employment.tfr_fund": requires_fact(
        "tfr_revaluation",
        "employment.tfr_fund",
        _REPORTED,
        "unknown TFR fund at 31 December of the year before: the December run "
        "of an employment that did not start in the year has a missing_fact "
        "tfr_fund blocker",
    ),
    "Employment.tfr_treasury_fund": requires_fact(
        "tfr",
        "employment.tfr_treasury_fund",
        _REPORTED,
        "unknown Fondo Tesoreria destination: a run that accrues TFR outside "
        "a pension fund has a missing_fact tfr_treasury_fund blocker",
    ),
    "Employment.public_end_of_service": requires_fact(
        "inps_employee",
        "employment.public_end_of_service",
        _REPORTED,
        "a covered public employment uses the contract type and hire date "
        "with a notice when no regime was stated; a missing_fact blocker "
        "remains when those facts or the TFR administrator are not known",
    ),
    "Employment.prior_extra_month_amount": requires_fact(
        "base_salary",
        "employment.prior_extra_month_amount",
        _REPORTED,
        "unknown extra remuneration already received at contract entry: "
        "a fourteenth payment for a worker employed by the entry date "
        "has a missing_fact prior_extra_month_amount blocker; zero states none, "
        "merit awards do not count",
    ),
    "Employment.erc_amount": requires_fact(
        "pension_fund_contribution",
        "employment.erc_amount",
        _REPORTED,
        "unknown ERC of the CCNL grafici editoriali (zero for an employment "
        "started after December 2020): an enrolment in Byblos "
        "uses the 1.9% rate of a worker without it, a run paying the "
        "tredicesima leaves the ERC out, and the run has a missing_fact "
        "erc_amount blocker",
    ),
    "Employment.pension_fund": requires_fact(
        "pension_fund_contribution",
        "employment.pension_fund",
        _REPORTED,
        "unknown enrolment: on every CCNL but domestic work the contributions "
        "are undetermined and the run has a missing_fact pension_fund blocker; "
        "NoPensionFund states the non-enrolment",
    ),
    **PERIOD_FACT_DEFAULTS,
}
