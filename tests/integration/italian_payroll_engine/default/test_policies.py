"""Every default of a public input field is classified.

A field of a public input type that has a default is either the fact
(``absence_is_fact``) or stands for a fact the caller has not stated
(``requires_fact``); see :mod:`italian_payroll_engine.default.policies`.
A new defaulted field without a classification, or a classification of a
field that no longer has a default, fails here.  The ``requires_fact``
fields honoured by a requirement are exactly the applicability facts of the
capability registry, and the facts an issue reports are ``reported``.
Every ``requires_fact`` field has a pair of requests, stated and left to its
default (:mod:`tests.integration.italian_payroll_engine.default.builders`).
"""

from __future__ import annotations

import dataclasses
import importlib
import inspect

import italian_payroll_engine
from italian_payroll_engine.capability.loaders import (
    load_capability_catalog,
)
from italian_payroll_engine.decision.fact.models import PUBLIC_FACTS
from italian_payroll_engine.default.models import (
    DefaultPolicy,
    FactEnforcement,
)
from italian_payroll_engine.default.policies import INPUT_DEFAULTS
from tests.integration.italian_payroll_engine.default.builders import (
    DEFAULT_CASES,
)

#: Namespaces whose types a caller builds a request from.
_INPUT_NAMESPACES = (
    "italian_payroll_engine",
    "italian_payroll_engine.inputs",
    "italian_payroll_engine.events",
)
#: Root names that are not input types: the facade and the results.
_NOT_INPUTS = frozenset({
    "PayrollEngine",
    "PeriodResult",
    "CompetenceYearResult",
    "TaxYearResult",
})
_CATALOG = load_capability_catalog(2026)

#: ``requires_fact`` fields without a case, and why.
_NOT_EXERCISED: dict[str, str] = {
    "EmployerProfile.licensed_beds": (
        "missing beds for a bed-dependent profile raises before producing a result; "
        "test_private_hospital_classification_text.py exercises the missing fact "
        "and the stated bed bands"
    ),
    "EmployerProfile.bank_service_lapsed_hours": (
        "read only after the conditional bank deadline; "
        "test_ricerca_bank_text.py tests the missing and stated fact"
    ),
    "EmployerProfile.bank_overtime_hourly_amount": (
        "read only for a service-prevented bank hour after its deadline; "
        "test_ricerca_bank_text.py tests the missing and stated fact"
    ),
    "HomeWorkFacts.ern_tariff_pay": (
        "pension fund cohort needs ERN tariff; textile pension tests check "
        "the missing-tariff error"
    ),
    "TerminationTFREvent.eligible_death_survivor": (
        "unknown recipient gives provisional death indemnity; "
        "test_textile_smi_death_text.py checks the issue"
    ),
    "HigherDuties.replaces_absent": (
        "honoured by the non-blocking higher_duties_passage_reached notice; "
        "test_unimatica_higher_duties_text.py::"
        "test_five_months_in_a_row_give_the_level"
    ),
    "SicknessEpisode.during_notice": (
        "honoured by the non-blocking sickness_during_notice_unstated notice; "
        "test_unimatica_notice_sickness_text.py::"
        "test_the_run_asks_when_a_notice_may_run"
    ),
    "DamageClaim.thing": (
        "honoured by the non-blocking damage_facts_unknown notice; tests/integration/"
        "italian_payroll_engine/personal_withholding/damage/test_services.py shows it"
    ),
    "DamageClaim.gross_fault": (
        "honoured by the non-blocking damage_facts_unknown notice; tests/integration/"
        "italian_payroll_engine/personal_withholding/damage/test_services.py shows it"
    ),
    "DamageClaim.event_in_year": (
        "honoured by the non-blocking damage_facts_unknown notice; tests/integration/"
        "italian_payroll_engine/personal_withholding/damage/test_services.py shows it"
    ),
    "Employment.paid_into_fund_before": (
        "honoured by the non-blocking fund_contributions_before_unknown notice; "
        "tests/knowledge/italian_payroll_engine/fund/"
        "test_prevedi_new_hires_text.py shows it"
    ),
    "PeriodFacts.earlier_ordinary_hours": (
        "read only for an operaio of the building trade in the fourth month or "
        "at the end; tests/knowledge/italian_payroll_engine/fund/"
        "test_prevedi_new_hires_text.py exercises the missing fact and the hours"
    ),
    "Permanent.entry_pay_clause": (
        "honoured by the non-blocking entry_pay_clause_unstated notice; "
        "tests/knowledge/italian_payroll_engine/compensation/"
        "test_logistica_craft_drivers_text.py shows it"
    ),
    "WorkInjuryEvent.inail_extra_months_pay": (
        "derived when not stated; tests/integration/italian_payroll_engine/absence/"
        "insured/ratei/test_handlers.py shows it"
    ),
    "WorkInjuryEvent.inail_recognized": (
        "only a stated refusal produces the non-blocking injury_refused_by_inail "
        "notice; test_distribuzione_coop_refused_injury_text.py exercises the "
        "refused, recognized and unstated cases"
    ),
    "WorkInjuryEvent.inail_ferie_pay": (
        "honoured by a non-blocking missing_fact notice; tests/integration/"
        "italian_payroll_engine/absence/insured/ratei/test_handlers.py shows it"
    ),
    "TfrAdvancePaid.taxable": (
        "read only when the TFR of the year of an advance is settled, which no "
        "registry pair reaches; tests/integration/italian_payroll_engine/severance/"
        "settlement/test_partial_fund.py exercises the stated and the missing fact"
    ),
    "TfrAdvancePaid.tax": (
        "read only when the TFR of the year of an advance is settled, which no "
        "registry pair reaches; tests/integration/italian_payroll_engine/severance/"
        "settlement/test_partial_fund.py exercises the stated and the missing fact"
    ),
    "WeatherStopEvent.days_in_year": (
        "read only for the CISOA of a farm worker, which no registry pair states; "
        "tests/integration/italian_payroll_engine/absence/insured/weather/farm/"
        "test_handlers.py exercises the stated and the missing fact"
    ),
    "WeatherStopEvent.daily_pay_before": (
        "read only for the CISOA of a farm worker, which no registry pair states; "
        "tests/integration/italian_payroll_engine/absence/insured/weather/farm/"
        "test_pay_before.py exercises the stated and the missing fact"
    ),
    "WorkInjuryEvent.contractual_wage_by_year": (
        "read only for the injury of a florovivaista, which no registry pair states; "
        "tests/integration/italian_payroll_engine/absence/insured/reference/"
        "test_rules.py exercises the stated and the missing fact"
    ),
    "WorkInjuryEvent.top_up_days_in_year": (
        "read only for the injury of a fixed-term florovivaista, which no registry "
        "pair states; tests/integration/italian_payroll_engine/absence/insured/term/"
        "test_policies.py exercises the stated and the missing fact"
    ),
    "WorkInjuryEvent.disease_days_before": (
        "honoured by the non-blocking occupational_disease_unstated notice; tests/"
        "unit/italian_payroll_engine/absence/insured/disease/test_rules.py shows it"
    ),
    "ImportedRatei.insurer_ratei": (
        "honoured by the non-blocking insurer_ratei_unknown notice; tests/"
        "integration/italian_payroll_engine/extra_month/insurer/test_services.py "
        "shows it"
    ),
    "OpeningBalances.insurer_ferie": (
        "honoured by the non-blocking insurer_ferie_unknown notice; tests/"
        "integration/italian_payroll_engine/leave/insurer/test_services.py shows it"
    ),
    "ImportedRatei.weighted": (
        "honoured by its default alone (pending): no blocker to compare; a "
        "takeover is paid in tests/integration/italian_payroll_engine/extra_month/"
        "test_takeover.py"
    ),
    "ImpatriatiRegime.minor_child": (
        "read only for a worker who requested the impatriati regime, which no "
        "registry pair states; tests/integration/italian_payroll_engine/regime/"
        "impatriati/test_rules.py exercises the stated and the unknown fact"
    ),
    "Employment.una_tantum_reduced_months": (
        "read only in the month of an una tantum whose clause reduces for the months "
        "lost, which no registry pair reaches; tests/unit/italian_payroll_engine/"
        "compensation/test_terziario_una_tantum.py exercises the stated and the "
        "missing fact"
    ),
    "Employment.weekly_shifts": (
        "read only by the Federmeccanica PAR hours of 18 and 21 weekly shifts, from "
        "2027, which no registry pair reaches; tests/unit/italian_payroll_engine/"
        "leave/permit/supplements/test_weekly_shifts.py exercises the stated and "
        "unknown fact"
    ),
    "PensionFundEnrolment.extra_deduction": (
        "read only when the contributions of a run exceed the deduction cap left, "
        "which no registry pair reaches; tests/unit/italian_payroll_engine/"
        "pension_fund/test_extra_deduction.py exercises the missing fact"
    ),
    "PriorYearTaxFacts.pay_above_ccnl": (
        "read only in the month of the elemento perequativo of a firm without "
        "second-level bargaining, which no registry pair reaches; tests/integration/"
        "italian_payroll_engine/compensation/equalisation/test_pay_above.py "
        "exercises the missing fact and the stated pay"
    ),
    "PriorYearTaxFacts.unprotected_absence_months": (
        "honoured by the non-blocking unprotected_absence_months_unknown notice of "
        "the April run of Telecomunicazioni, not a blocker; its unit tests show it"
    ),
    "PriorYearTaxFacts.unpaid_absence_days": (
        "read only in November 2027 by the Turismo guarantee element of a firm "
        "without second-level bargaining, which no registry pair reaches; tests/"
        "integration/italian_payroll_engine/compensation/"
        "test_turismo_guarantee_issues.py exercises the missing fact and the stated "
        "days"
    ),
    "OvertimeEvent.in_periodic_shift": (
        "read only by an overtime event in the Federmeccanica regime of the quote "
        "esenti in a firm up to 200 employees, which no registry pair states; "
        "tests/integration/italian_payroll_engine/working_time/overtime/quota/"
        "test_quota.py "
        "exercises the missing fact and the stated status"
    ),
    **dict.fromkeys(
        (
            "OvertimeEvent.third_shift_week",
            "HolidayWorkEvent.third_shift_week",
            "NightShiftEvent.third_shift_week",
        ),
        "read only by a CCNL with another hour in the week of the third shift; tests/"
        "integration/italian_payroll_engine/working_time/week/shift/test_rules.py "
        "exercises the notice and the stated week",
    ),
    "OvertimeEvent.supplementary_hours_before": (
        "read only by part-time supplementary hours of a CCNL whose rate rises past "
        "a yearly share; tests/integration/"
        "italian_payroll_engine/working_time/overtime/supplementary/"
        "test_supplementary.py exercises the missing fact and the stated hours"
    ),
    "OvertimeEvent.weekly_hours_before": (
        "read only by an overtime tier or a weekly limit of the supplementary "
        "hours; tests/unit/italian_payroll_engine/working_time/"
        "test_yearly_pricing.py exercises the missing fact"
    ),
    "OvertimeEvent.agreed_annual_hours": (
        "read with supplementary_hours_before; tests/integration/"
        "italian_payroll_engine/working_time/overtime/supplementary/"
        "test_supplementary.py exercises it"
    ),
    "OvertimeEvent.weekly_supplementary_hours_before": (
        "read only by part-time supplementary hours of a CCNL whose premium starts "
        "at a later hour of the week, which no registry pair reaches; tests/"
        "integration/italian_payroll_engine/working_time/overtime/tier/"
        "test_policies.py exercises the notice and the stated hours"
    ),
    "OvertimeEvent.multiweek_hours_before": (
        "read only by a multi-week event of a CCNL whose premiums rise past a "
        "threshold of hours; tests/integration/"
        "italian_payroll_engine/working_time/overtime/multiweek/"
        "test_multiweek_excess.py exercises the missing fact and the stated "
        "hours"
    ),
    "ParentalLeaveEvent.individual_income": (
        "read only past the indemnified months, which no registry pair reaches; "
        "tests/integration/italian_payroll_engine/absence/insured/parental/"
        "test_handlers.py exercises the missing fact and both sides of the income"
    ),
    "ParentalLeaveEvent.prolonged": (
        "honoured by the non-blocking parental_prolongation_unstated notice past "
        "the indemnified months, not a blocker; test_prolongation shows it"
    ),
    **dict.fromkeys(
        (
            "ParentalLeaveEvent.taken_by_father",
            "HourlyParentalLeaveEvent.taken_by_father",
        ),
        "honoured by the non-blocking parental_parent_unknown notice where the "
        "father has a different top-up; test_distribuzione_coop_family_leave_text.py "
        "checks the stated and unstated pay and the notice for both event types",
    ),
    "HourlyParentalLeaveEvent.individual_income": (
        "read only past the indemnified months; tests/integration/"
        "italian_payroll_engine/absence/insured/parental/hourly/test_handlers.py "
        "exercises the missing fact"
    ),
    "PriorYearTaxFacts.arrears_unused_deductions": (
        "read only by the una tantum share of earlier years, which no registry pair "
        "pays; tests/unit/italian_payroll_engine/compensation/una_tantum/"
        "test_rules.py carries it into the arrears event"
    ),
    "EmployerProfile.inail_rate": (
        "pending: without the rate no premium is accrued and no blocker raised; "
        "tests/integration/italian_payroll_engine/contribution/test_inail.py "
        "exercises both sides"
    ),
    "PersonalWithholding.installment": (
        "only two garnishments of one kind read it as a fact, which no registry pair "
        "states; tests/integration/italian_payroll_engine/personal_withholding/"
        "test_services.py exercises the missing-fact issue and the stated amounts"
    ),
    "PersonalWithholding.whole_at_end": (
        "read only for an advance of the employer left at the end of the employment, "
        "which no registry pair states; tests/integration/italian_payroll_engine/"
        "personal_withholding/advance/test_rules.py exercises the three values"
    ),
    "AbsenceEvent.reason": (
        "read only for a rest-day holiday under a CCNL that pays none in a "
        "disciplinary suspension, which no registry pair states; tests/unit/"
        "italian_payroll_engine/compensation/sunday_holiday/suspension/test_rules.py "
        "exercises the notice and the stated reasons"
    ),
    "HolidayWorkEvent.in_periodic_shift": (
        "read only by the ANCE bands that exclude shift workers (operai art. 19 "
        "Sunday rest, impiegati art. 54 night-holiday); the registry's pairs run "
        "Concia, whose holiday bands never read it; tests/integration/"
        "italian_payroll_engine/working_time/test_ance_ordinary_premiums.py and "
        "test_ance_impiegati_premiums.py exercise the stated and unknown fact"
    ),
    "Employment.level_started_on": (
        "only the Confetra 6J level before 2026 reads this date, but this registry's "
        "period pairs run in 2026 (the bundle has no 2025 tax tables); tests/"
        "integration/italian_payroll_engine/compensation/element/"
        "test_level_transition.py exercises the missing-fact issue and its absence "
        "after the mandatory cutoff"
    ),
    "InpsSicknessBase.full_month_pay": (
        "read only for an impiegato whose month before the illness was not worked in "
        "full; the cases run an operaio of industria, and INPS does not cover the "
        "impiegati of industria; tests/unit/italian_payroll_engine/sickness/base/"
        "test_rules.py shows the fallback"
    ),
    "EmployerProfile.legacy_section_applicable": (
        "read only when a listed holiday overlaps sickness or injury under a "
        "legacy-section CCNL rule; tests/integration/italian_payroll_engine/sickness/"
        "holiday/test_legacy_section.py compares stated and unknown employer facts"
    ),
    "EmployerProfile.flexibility_programme_month": (
        "read only with flexibility weeks of a CCNL that sets their permits (Studi "
        "art. 92), which the cases do not run; tests/integration/"
        "italian_payroll_engine/leave/flexibility/test_services.py compares the "
        "stated and the unknown month"
    ),
    "EmployerProfile.patron_saint_day": (
        "local patron saint dates are specific to each CCNL and employer; tests/unit/"
        "italian_payroll_engine/sickness/holiday/test_patron_day.py and "
        "test_rollout.py compare stated and unknown dates directly"
    ),
    "EmployerProfile.funds_joined_on": (
        "read only for a fund whose fee is owed when the firm joins (Fondo Est, "
        "Autoscuole), which the cases do not run; tests/knowledge/"
        "italian_payroll_engine/"
        "fund/test_first_enrolment_fees_text.py compares stated and unknown days"
    ),
    "EmployerProfile.fund_rates": (
        "read only for a fund the employer names and the CCNL prints no rate of "
        "(Commercio art. 259), which the cases do not run; tests/integration/"
        "italian_payroll_engine/fund/health/default/test_on_statement.py compares "
        "both"
    ),
    "EmployerProfile.building_reduction": (
        "read only on a full-time operaio of a building firm, which the cases do not "
        "run; tests/integration/italian_payroll_engine/contribution/building/"
        "test_services.py shows the notice of the default and the stated cut"
    ),
    "EmployerProfile.territorial_shares": (
        "read only on a run of an edilizia-industria province whose CCNL declares "
        "territorial_conditions, which the cases do not run; tests/integration/"
        "italian_payroll_engine/territorial/test_conditions.py exercises the notice "
        "of the default and the stated shares"
    ),
    "EmployerProfile.options": (
        "no bundled CCNL declares an option without a default, and the cases run the "
        "Concia D2, which declares none; tests/integration/italian_payroll_engine/"
        "compensation/sunday_holiday/test_patron_option.py exercises the missing "
        "choice and the stated one"
    ),
    "EmployerProfile.contractual_funds": (
        "read only by a CCNL with health_funds, which the cases do not run; tests/"
        "integration/italian_payroll_engine/fund/health/test_services.py shows its "
        "blocker"
    ),
    "EmployerProfile.permit_carryover": (
        "read only by a CCNL with a permit_deadline (Commercio art. 158) on the runs "
        "of December and of the deadline, which the cases do not run; tests/"
        "integration/italian_payroll_engine/leave/test_permit_deadline.py shows its "
        "blocker"
    ),
    "EmployerProfile.agricultural_zone": (
        "read by the agricoltura rates only, and the cases run the Concia D2 "
        "of industria; test_services_contract_agricultural_zone shows its blocker"
    ),
    "FixedTerm.peak_period": (
        "an unknown cause takes the new-hire ramp and marks the leave balance "
        "inexact, without an issue to compare; tests/integration/"
        "italian_payroll_engine/leave/test_fipe_balneari_seasonal.py shows it; the "
        "notice on who pays an INPS indemnity does not block; tests/knowledge/"
        "italian_payroll_engine/sickness/test_turismo_inps_indemnity_text.py shows it"
    ),
    "SicknessEpisode.dependants": (
        "the notice of the reduced days does not block, so no fact is required; "
        "tests/knowledge/italian_payroll_engine/sickness/"
        "test_autoferro_sickness_text.py shows it"
    ),
    "SicknessEpisode.has_dependants": (
        "the notice of a hospital stay does not block, so no fact is required; "
        "tests/knowledge/italian_payroll_engine/sickness/"
        "test_turismo_inps_indemnity_text.py "
        "shows it"
    ),
    "FixedTerm.term_ends_on": (
        "read only on the early end of a fixed-term contract of a CCNL that "
        "pays the pay left to the term, on the seasonal supplement of a "
        "seasonal business and on a term extended by rest, which no registry "
        "pair reaches; "
        "tests/knowledge/italian_payroll_engine/termination/"
        "test_fixed_term_end_text.py "
        "shows its missing_fact issue and "
        "tests/knowledge/italian_payroll_engine/compensation/"
        "test_fipe_seasonal_supplement_text.py its MissingRequiredFactError"
    ),
    "FixedTerm.qualifying_years": (
        "an OTD run from 2027 raises MissingRequiredFactError without it: no result "
        "to compare; tests/integration/italian_payroll_engine/compensation/"
        "fixed_term/test_additional_element.py shows it"
    ),
    "CommissionFacts.fixed_part": (
        "a month with commissions of Commercio raises MissingRequiredFactError "
        "without it: no result to compare; tests/unit/italian_payroll_engine/"
        "variable_pay/commission/guarantee/test_guarantee.py shows it"
    ),
    "PeriodFacts.contributable_hours": (
        "a domestic CCNL raises MissingRequiredFactError without it: the "
        "default yields no result to compare; other CCNLs do not read it"
    ),
    "Apprentice.track": (
        "a level with several tracks raises InvalidInputError without it, and "
        "the unique track of a level is the fact: no result to compare"
    ),
    "Apprentice.school_year": (
        "a dual track paying by school year raises MissingRequiredFactError "
        "without it; no other run reads it: no result to compare"
    ),
    "Apprentice.programme_months": (
        "a dual track paying by the half or length of the programme raises "
        "MissingRequiredFactError without it: no result to compare"
    ),
    "Apprentice.hired_on_unemployment_benefit": (
        "read only in the twelve months after a dated training track (Assofarm), "
        "which the cases do not run; tests/integration/italian_payroll_engine/"
        "apprenticeship/completion/test_benefit.py shows its blocker and both stated "
        "hires"
    ),
    "Apprentice.valuation_passed": (
        "read only by a track with a valuation (Lavanderie industriali to A2), "
        "which the cases do not run; "
        "tests/knowledge/italian_payroll_engine/apprenticeship/"
        "test_lavanderie_apprentice_valuation_text.py shows its notice and "
        "both outcomes"
    ),
    "Apprentice.objective_one_area": (
        "a CCNL paying the apprentices of the Objective 1 areas apart raises "
        "MissingRequiredFactError without it: no result to compare; tests/knowledge/"
        "italian_payroll_engine/apprenticeship/area/"
        "test_calzaturiero_objective_one.py shows it"
    ),
    "Apprentice.hours": (
        "a first- or third-level apprentice raises MissingRequiredFactError "
        "without it; a professionalising one does not read it"
    ),
    "Apprentice.ratei_hours": (
        "the final settlement of a first- or third-level apprentice "
        "liquidating extra months raises MissingRequiredFactError without "
        "it; no other run reads it: no result to compare"
    ),
    "Employment.fund_opt_ins": (
        "read only from 1 June 2029 (Alimentari FASA), a tax year the bundle has no "
        "tables for: no run to compare; tests/unit/italian_payroll_engine/fund/"
        "health/test_opt_in.py shows its missing_fact"
    ),
    "Employment.union_dues_amount": (
        "read only under a signed delegation of a CCNL that sets no share "
        "(Commercio, Terziario Confesercenti, DMO), which no registry pair "
        "states; tests/knowledge/italian_payroll_engine/personal_withholding/"
        "test_delegated_union_dues_text.py shows its missing_fact"
    ),
    "Employment.funds_joined_before": (
        "read only for a fee owed at the first enrolment in a fund, by a worker "
        "hired in the month of the run, which no registry pair states; tests/unit/"
        "italian_payroll_engine/fund/health/test_enrolment_rules.py shows the notice "
        "and the stated values"
    ),
    "Employment.funds_paid_this_year": (
        "read only for a quadro of QuAS in the month of the hiring, which no "
        "registry pair states; tests/knowledge/italian_payroll_engine/fund/"
        "test_quas_first_year_text.py shows the notice and the stated values"
    ),
    "Dependent.birth_date": (
        "a child without it raises InvalidInputError, and no other dependant "
        "reads it: no result to compare"
    ),
    "OpeningBalances.leave_balances": (
        "read only by the run that closes an employment of a CCNL with a sourced "
        "basis for the residual leave (Commercio), not the Concia D2 of the cases; "
        "tests/unit/italian_payroll_engine/leave/settlement shows its missing_fact"
    ),
    "EmploymentPeriod.recover_excess_ferie": (
        "read only by the run that closes an employment with ferie taken "
        "beyond the accrual, under a CCNL that lets the employer withhold "
        "them (Autoscuole); tests/knowledge/italian_payroll_engine/leave/"
        "test_autoscuole_excess_text.py shows its missing_fact"
    ),
}


#: ``reported`` or ``requirement`` fields whose cases show no blocker naming
#: the fact, and why.
_NAMES_NOT_SHOWN: dict[str, str] = {
    "PeriodFacts.qualifying_second_level_paid": (
        "honoured by the non-blocking equalisation_qualifying_pay_unstated notice; "
        "the Uniontessile art. 12 ter text test checks the notice and amount"
    ),
    "NoticeIndemnityEvent.retirement_conditions_met": (
        "read as not met, the ordinary case: a notice names the fact and blocks nothing"
    ),
    "SeniorityFact.step_months_adjustment": (
        "a notice names it: the step is paid as after a positive assessment"
    ),
    "SeniorityFact.apprenticeship_months": (
        "a notice names it: the increments of the service alone are paid"
    ),
    "Employment.weekly_hours": (
        "every CCNL whose notice is set by the weekly hours is domestic, and a "
        "domestic run without them raises MissingRequiredFactError before the notice "
        "asks; tests/integration/italian_payroll_engine/termination/notice/band/"
        "test_domestic.py exercises the notice question"
    ),
    **dict.fromkeys(
        (
            "Employment.service_lodging",
            "ServiceLodging.cadastral_income",
            "ServiceLodging.employer_expenses",
            "ServiceLodging.heating_months",
            "ServiceLodging.autonomous_heating_refund",
            "ServiceLodging.energy_substitute",
        ),
        "honoured by the non-blocking service_lodging notice, not a blocker; "
        "test_lodging_rules shows the notice",
    ),
    "Employment.assigned_tasks": (
        "honoured by the non-blocking assigned_tasks_unstated notice, not a "
        "blocker; the tests of compensation.task show the notice"
    ),
    "Employment.work_pattern": (
        "honoured by the non-blocking holiday_weekdays_unknown notice, not a "
        "blocker; test_domestic_night_text shows the notice"
    ),
    "Employment.holiday_company_offset": (
        "honoured by the non-blocking legacy_holiday_company_offset_unstated "
        "notice, not a blocker; the legacy holiday tests show the notice"
    ),
    "DisciplinaryFineEvent.unjustified_absence": (
        "honoured by the non-blocking disciplinary_fine_reason_unstated notice, "
        "not a blocker; test_fine_cap shows the notice"
    ),
    "DisciplinaryFineEvent.absence_days": (
        "honoured by the same notice, not a blocker; test_turismo_fine_text shows it"
    ),
    "TerminationTFREvent.official_rate": (
        "honoured by the non-blocking tfr_late_interest_rate_unstated notice, "
        "not a blocker; the late TFR interest tests show the notice"
    ),
    "PeriodFacts.agreed_diaria_average": (
        "honoured by the non-blocking agreed_diaria_average_unknown notice, not "
        "a blocker; test_diaria_issue shows the notice"
    ),
    "PeriodFacts.supplementary_average": (
        "honoured by the non-blocking supplementary_average_unstated notice, not "
        "a blocker; test_supplementary_notice shows the notice"
    ),
    "PeriodFacts.prior_year_work_allowances": (
        "honoured by the non-blocking prior_year_work_allowances_unknown notice, "
        "not a blocker; employment/fact/ferie_allowance/test_rules shows the notice"
    ),
    "PeriodFacts.piecework_hourly_average": (
        "honoured by the non-blocking piecework_hourly_average_unknown notice, not "
        "a blocker; test_piecework_absence_text shows the notice"
    ),
    "PeriodFacts.agreed_diaria_days": (
        "honoured by the non-blocking agreed_diaria_days_unknown notice, not a "
        "blocker; test_diaria_issue shows the notice"
    ),
    "PeriodFacts.thirteenth_reduced_ratei": (
        "earlier absence history is a nonblocking thirteenth notice; the "
        "agreement-specific default pair is tested in the builder"
    ),
    "PeriodFacts.thirteenth_shift_months": (
        "honoured by the non-blocking thirteenth_shift_months_unknown notice, not a "
        "blocker; test_shift_months_issue shows the notice"
    ),
    "PeriodFacts.ferie_shift_share": (
        "honoured by the non-blocking ferie_shift_share_unknown notice, not a "
        "blocker; the months test of the shift facts shows the notice"
    ),
    "PeriodFacts.fourteenth_shift_months": (
        "honoured by the non-blocking fourteenth_shift_months_unknown notice, not a "
        "blocker; test_shift_months_issue shows the notice"
    ),
    "InpsBaseYtd.other_employers_additional_ivs": (
        "read by the December run settling the additional 1% IVS with a base "
        "of other employers; test_opening_balances_import shows its blocker"
    ),
}


def _input_types() -> dict[str, type]:
    types: dict[str, type] = {}
    for namespace in _INPUT_NAMESPACES:
        module = importlib.import_module(namespace)
        types.update(
            (name, obj)
            for name in module.__all__
            if name not in _NOT_INPUTS
            and inspect.isclass(obj := getattr(module, name))
            and dataclasses.is_dataclass(obj)
        )
    return types


def _has_default(field: dataclasses.Field[object]) -> bool:
    return field.init and (
        field.default is not dataclasses.MISSING
        or field.default_factory is not dataclasses.MISSING
    )


def _defaulted_fields() -> set[str]:
    return {
        f"{name}.{field.name}"
        for name, cls in _input_types().items()
        for field in dataclasses.fields(cls)
        if _has_default(field)
    }


def test_the_scan_sees_the_request_types() -> None:
    """The scan is not vacuous: it finds the residence of PeriodFacts."""
    assert "PeriodFacts.regione" in _defaulted_fields()
    assert {"PeriodResult.run", "PeriodResult.mode"}.isdisjoint(_defaulted_fields())
    assert all(hasattr(italian_payroll_engine, name) for name in _NOT_INPUTS)


def test_every_defaulted_public_field_is_classified() -> None:
    """A defaulted field of a public input type has a classification."""
    assert sorted(_defaulted_fields() - set(INPUT_DEFAULTS)) == []


def test_every_classification_names_a_defaulted_public_field() -> None:
    """No classification outlives its field or its default."""
    assert sorted(set(INPUT_DEFAULTS) - _defaulted_fields()) == []


def test_a_required_fact_names_a_capability_of_the_registry() -> None:
    """The capability a ``requires_fact`` field feeds is in the registry."""
    features = {entry.feature for entry in _CATALOG.capabilities}
    unknown = {
        name: default.capability
        for name, default in INPUT_DEFAULTS.items()
        if default.policy is DefaultPolicy.REQUIRES_FACT
        and default.capability not in features
    }
    assert unknown == {}


def test_requirements_are_the_applicability_facts_of_the_registry() -> None:
    """A field is honoured by a requirement exactly when the registry says so."""
    declared = {
        (default.capability, default.fact)
        for default in INPUT_DEFAULTS.values()
        if default.enforcement is FactEnforcement.REQUIREMENT
    }
    registry = {
        (entry.feature, fact)
        for entry in _CATALOG.capabilities
        for fact in entry.applicability_facts
    }
    assert declared == registry


def test_a_fact_an_issue_names_is_reported() -> None:
    """The fields a ``missing_fact`` issue names are ``reported``."""
    enforcement = {
        path: INPUT_DEFAULTS[path].enforcement for path in PUBLIC_FACTS.values()
    }
    assert set(enforcement.values()) == {FactEnforcement.REPORTED}


def _required_fields(*enforcements: FactEnforcement) -> set[str]:
    return {
        name
        for name, default in INPUT_DEFAULTS.items()
        if default.policy is DefaultPolicy.REQUIRES_FACT
        and (not enforcements or default.enforcement in enforcements)
    }


def test_every_required_fact_has_a_default_case() -> None:
    """Each ``requires_fact`` field is run stated and left to its default.

    The cases feed the metamorphic test of
    ``tests/integration/italian_payroll_engine/api/test_default_facts.py``:
    the true fact
    never has more blockers than its default.  A field without a case
    states why.
    """
    covered = set(DEFAULT_CASES) | set(_NOT_EXERCISED)
    assert set(DEFAULT_CASES).isdisjoint(_NOT_EXERCISED)
    assert sorted(covered ^ _required_fields()) == []


def test_a_blocking_default_shows_its_blocker() -> None:
    """A field honoured by a blocker has a case where the default shows it."""
    blocking = _required_fields(FactEnforcement.REPORTED, FactEnforcement.REQUIREMENT)
    shown = {
        name
        for name, cases in DEFAULT_CASES.items()
        if any(case.names is not None for case in cases)
    }
    expected = blocking - set(_NOT_EXERCISED) - set(_NAMES_NOT_SHOWN)
    assert sorted(expected - shown) == []
    assert set(_NAMES_NOT_SHOWN) <= blocking - shown
