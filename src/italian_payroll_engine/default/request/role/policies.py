"""Defaults of roles, promotions, former-worker holidays and garnishments."""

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


ROLE_DEFAULTS: Mapping[str, FieldDefault] = {
    "PersonalWithholding.installment": requires_fact(
        "personal_withholdings",
        "personal_withholdings.installment",
        FactEnforcement.REPORTED,
        "a garnishment takes the legal fraction; two of one kind without their "
        "ordinanze's amounts (art. 553 c.p.c.) report an installment blocker",
    ),
    "PersonalWithholding.whole_at_end": requires_fact(
        "personal_withholdings",
        "personal_withholdings.whole_at_end",
        FactEnforcement.REPORTED,
        "the last run withholds the installment of an advance only, with a "
        "provisional employer_advance_residual issue naming whole_at_end",
    ),
    "Employment.higher_duties": absence_is_fact("no duties of a higher level"),
    "HigherDuties.ended_on": absence_is_fact("the duties still go on"),
    "HigherDuties.replaces_absent": requires_fact(
        "base_salary",
        "employment.higher_duties.replaces_absent",
        FactEnforcement.REPORTED,
        "unknown whether the worker stands in for one absent who keeps the job: "
        "the time counts towards the level, and the non-blocking "
        "higher_duties_passage_reached notice asks for the fact",
    ),
    "SeniorityPromotion.earlier": absence_is_fact(
        "no earlier nomination that restarts the step clock; for repricing only, "
        "an earlier promotion may also be omitted when its increments no longer "
        "need to be kept"
    ),
    "SicknessEpisode.thermal_cure": absence_is_fact("an illness, not a cure"),
    "PersonalWithholding.damage": absence_is_fact("no damage the CCNL measures"),
    "DamageClaim.acknowledged": absence_is_fact("not signed before the union"),
    "DamageClaim.excess": absence_is_fact("no insurance with an excess"),
    "DamageClaim.thing": requires_fact(
        "personal_withholdings",
        "personal_withholdings.damage.thing",
        FactEnforcement.REPORTED,
        "unknown thing damaged: the general measure of the CCNL, the lower one, "
        "with a non-blocking damage_facts_unknown notice",
    ),
    "DamageClaim.gross_fault": requires_fact(
        "personal_withholdings",
        "personal_withholdings.damage.gross_fault",
        FactEnforcement.REPORTED,
        "unknown intent or gross fault: the limited charge, with a non-blocking "
        "damage_facts_unknown notice",
    ),
    "DamageClaim.event_in_year": requires_fact(
        "personal_withholdings",
        "personal_withholdings.damage.event_in_year",
        FactEnforcement.REPORTED,
        "unknown number of the damage in the year: a light vehicle is charged "
        "the full measure, with a non-blocking damage_facts_unknown notice",
    ),
    "Employment.assigned_tasks": requires_fact(
        "base_salary",
        "employment.assigned_tasks",
        FactEnforcement.REPORTED,
        "unknown tasks entrusted to a porter (Portieri art. 115): their "
        "allowances are not paid, but the on-call duty of a full-time contract, "
        "with a non-blocking assigned_tasks_unstated notice",
    ),
    "Employment.holiday_company_offset": requires_fact(
        "base_salary",
        "employment.holiday_company_offset",
        FactEnforcement.REPORTED,
        "unknown company holiday compensation: a Confapi former legal operaio "
        "with an eligible weekday holiday or weekend Epiphany is paid the "
        "holiday hours in full with a non-blocking holiday_company_offset "
        "notice; zero states none",
    ),
    "Permanent.entry_pay_clause": requires_fact(
        "base_salary",
        "permanent.entry_pay_clause",
        FactEnforcement.REPORTED,
        "unknown entry pay clause of a CCNL with two for one worker (Logistica "
        "art. 5 of the craft section and art. 11 ter): the first is paid, with "
        "a non-blocking entry_pay_clause_unstated notice",
    ),
    "Employment.una_tantum_reduced_months": requires_fact(
        "una_tantum",
        "employment.una_tantum_reduced_months",
        FactEnforcement.REPORTED,
        "unknown months of the covered period lost to unpaid absences, part "
        "time (left out where the clause pays it a flat share) and agreed "
        "reductions of hours: an una tantum whose clause "
        "reduces for them is not paid and its decision is incomplete with "
        "una_tantum_reduced_months_missing, with a missing_fact blocker; zero "
        "states none",
    ),
    "Employment.una_tantum_advance": absence_is_fact(
        "no employer-confirmed advance to offset against this run's one-off"
    ),
    "Employment.fund_opt_ins": requires_fact(
        "contractual_funds",
        "employment.fund_opt_ins",
        FactEnforcement.REPORTED,
        "unknown choice of a fund that covers only the worker paying its "
        "worker share (Alimentari FASA from 1 June 2029) or that the worker "
        "may waive in writing (FIA, impiegati agricoli): nothing is posted "
        "for it, with a missing_fact fund_opt_ins blocker, or a notice when the "
        "worker joins by a request (Legno, ALTEA); an empty set "
        "states that the worker pays none",
    ),
    "Employment.funds_joined_before": requires_fact(
        "contractual_funds",
        "employment.funds_joined_before",
        FactEnforcement.REPORTED,
        "unknown earlier enrolment in a fund whose fee is owed at the first "
        "one (QuAS, Turismo art. 144 c. 3): the fee is charged in the month of "
        "hiring with a non-blocking fund_first_enrolment_unknown notice; an "
        "empty set states that the worker was in none",
    ),
    "Employment.funds_paid_this_year": requires_fact(
        "contractual_funds",
        "employment.funds_paid_this_year",
        FactEnforcement.REPORTED,
        "unknown whether an earlier employer paid the year of a fund the first "
        "employer of the year pays whole (QuAS regulation art. 3): the year is "
        "charged in the month of hiring with a non-blocking "
        "fund_year_paid_before_unknown notice; an empty set states that none did. "
        "It leaves out the welfare of the year already given, or not due in an "
        "unpaid leave",
    ),
    "Employment.paid_into_fund_before": requires_fact(
        "pension_fund_contribution",
        "employment.paid_into_fund_before",
        FactEnforcement.REPORTED,
        "unknown contributions into the fund in an earlier employment: a new "
        "hire of the building CCNLs is taken as one who paid none, so the "
        "Prevedi contribution starts from the fourth month, with a "
        "non-blocking fund_contributions_before_unknown notice",
    ),
    "EmployerProfile.funds_joined_on": requires_fact(
        "contractual_funds",
        "employer.funds_joined_on",
        FactEnforcement.REPORTED,
        "unknown day the firm joined a fund that charges a fee for it (Fondo "
        "Est, Commercio): no fee, with a non-blocking "
        "fund_firm_joining_unknown notice of the amount in the month of hiring",
    ),
    "EmployerProfile.fund_rates": requires_fact(
        "contractual_funds",
        "employer.fund_rates",
        FactEnforcement.REPORTED,
        "unknown rate of a fund the employer names and the CCNL prints no "
        "measure of (Commercio art. 259): nothing is posted for it, with a "
        "non-blocking contractual_fund_rate_unknown notice",
    ),
    "Employment.roles": requires_fact(
        "base_salary",
        "employment.roles",
        FactEnforcement.REPORTED,
        "unknown roles: a run whose level has an allowance restricted to a role "
        "in force leaves it out and has a missing_fact roles blocker, unless "
        "the role is the one of the quadri and the category is stated; a "
        "supplement the CCNL pays apart for a role is not derived; a "
        "trasferta the CCNL pays to one role only is rejected; an empty "
        "set states that the worker holds no role",
    ),
}
