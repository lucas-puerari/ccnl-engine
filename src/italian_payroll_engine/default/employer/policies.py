"""Defaults of the employer facts of a request."""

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

__all__ = ["EMPLOYER_DEFAULTS"]

_REPORTED = FactEnforcement.REPORTED

#: Classification of the defaulted fields of the employer and its elements.
EMPLOYER_DEFAULTS: Mapping[str, FieldDefault] = {
    "EmployerProfile.activity": requires_fact(
        "notte_festivi_turni_substitute_tax",
        "employer.activity",
        _REPORTED,
        "unknown activity: the regime that excludes some activities is "
        "undetermined, with a blocker; a CCNL covering construction or "
        "stone-working takes its own default for the CIGO, with a notice (Edilizia "
        "Artigianato: construction), or has an incomplete CIGO employer rate",
    ),
    "EmployerProfile.public_life_insurance": requires_fact(
        "inps_employee",
        "employer.public_life_insurance",
        _REPORTED,
        "the value the CCNL fixes; on a CCNL of the public administrations "
        "whose employers differ, the Assicurazione Sociale Vita is left out "
        "and the run has a missing_fact public_life_insurance blocker",
    ),
    "EmployerProfile.seasonal_rate": requires_fact(
        "base_salary",
        "employer.seasonal_rate",
        _REPORTED,
        "the seasonal supplement of a territorial agreement is left out: a "
        "seasonal_rate blocker in a seasonal business, else a notice",
    ),
    "EmployerProfile.cigs_indotto": requires_fact(
        "inps_employer",
        "employer.cigs_indotto",
        _REPORTED,
        "unknown indotto: a craft firm above fifteen employees is charged no "
        "CIGS, with an incomplete cigs_indotto_unknown issue",
    ),
    "EmployerProfile.cuaf_exemption": requires_fact(
        "inps_employer", "employer.cuaf_exemption", _REPORTED, "CUAF charged, blocker"
    ),
    "EmployerProfile.fis_reduction": requires_fact(
        "inps_employee",
        "employer.fis_reduction",
        _REPORTED,
        "the full FIS rate; an employer of the fondo di integrazione salariale "
        "with up to five employees has a missing_fact fis_reduction blocker",
    ),
    "EmployerProfile.agricultural_zone": requires_fact(
        "inps_employer",
        "employer.agricultural_zone",
        _REPORTED,
        "the full employer rates; an agricultural run has a missing_fact "
        "agricultural_zone blocker",
    ),
    "EmployerProfile.building_reduction": requires_fact(
        "inps_employer",
        "employer.building_reduction",
        _REPORTED,
        "the full employer rates; a run of a full-time operaio of a building firm "
        "carries a non-blocking building_reduction_unknown notice",
    ),
    "EmployerProfile.provincial_pay_element": requires_fact(
        "base_salary",
        "employer.provincial_pay_element",
        _REPORTED,
        "the national element a provincial one replaces is left out; a level "
        "that pays one (Commercio terzo elemento) and a CCNL with a floor alone "
        "(Operai agricoli) have a missing_fact provincial_pay_element blocker",
    ),
    "EmployerProfile.second_level_premium": requires_fact(
        "base_salary",
        "employer.second_level_premium",
        _REPORTED,
        "the element a company premium replaces is left out; a level that "
        "pays one (Unionalimentari elemento di garanzia retributiva, the "
        "June elemento perequativo of the metalmeccanici) has a missing_fact "
        "second_level_premium blocker; an element the CCNL data pays by "
        "default (Chimica elemento perequativo) is paid with a notice",
    ),
    "EmployerProfile.subsector": requires_fact(
        "overtime",
        "employer.subsector",
        _REPORTED,
        "the overtime of a CCNL that sets it by sub-sector (Alimentari art. "
        "31) is priced with its first table and an una tantum with a table for "
        "each (Autostrade) is not paid, with a missing_fact subsector blocker",
    ),
    "EmployerProfile.inps_sector": requires_fact(
        "inps_employer",
        "employer.inps_sector",
        _REPORTED,
        "the INPS sector of the CCNL; a CCNL applied by employers of more "
        "than one sector (Logistica) has a missing_fact inps_sector blocker, "
        "or reads its core sector with a notice (Igiene ambientale); a firm "
        "INPS puts in another sector than its CCNL (Commercio) states it",
    ),
    "EmployerProfile.permit_carryover": requires_fact(
        "leave",
        "employer.permit_carryover",
        _REPORTED,
        "on a CCNL that leaves the employer to pay the permits of a year at "
        "its end or at a deadline of the next year (Commercio art. 158), the "
        "runs of December and of the deadline pay nothing, with a "
        "missing_fact permit_carryover blocker",
    ),
    "EmployerProfile.bank_service_lapsed_hours": requires_fact(
        "leave",
        "employer.bank_service_lapsed_hours",
        _REPORTED,
        "unknown hours whose rest service prevented: the bank stays open and "
        "no conditional payout is made, with a non-blocking missing-fact notice",
    ),
    "EmployerProfile.bank_overtime_hourly_amount": requires_fact(
        "leave",
        "employer.bank_overtime_hourly_amount",
        _REPORTED,
        "unknown full overtime hourly amount: the service-prevented bank hours "
        "stay open and unpaid, with a non-blocking missing-fact notice",
    ),
    "EmployerProfile.legacy_section_applicable": requires_fact(
        "sickness",
        "employer.legacy_section_applicable",
        _REPORTED,
        "unknown legacy section: a holiday during sickness or injury is not "
        "topped up under a rule restricted to employers carried forward "
        "from a previous CCNL, and a pay element set by section (Logistica EDR "
        "2011) is paid as outside it, with a missing_fact blocker; a trasferta "
        "paid apart there (Logistica art. 79) is rejected naming it",
    ),
    "EmployerProfile.patron_saint_day": requires_fact(
        "sunday_holiday",
        "employer.patron_saint_day",
        _REPORTED,
        "unknown local holiday: a CCNL that pays the patron saint holiday on a "
        "Sunday pays no quota for it, with a patron_saint_day notice that does "
        "not block the payment; no holiday target in sickness either",
    ),
    "EmployerProfile.flexibility_programme_month": requires_fact(
        "leave",
        "employer.flexibility_programme_month",
        FactEnforcement.PENDING,
        "unknown start of the programme of flexibility: the permits of its "
        "weeks are kept by calendar year, marked inexact, and no payment of "
        "the hours left is made before the end of the employment",
    ),
    "EmployerProfile.inail_rate": requires_fact(
        "inail",
        "employer.inail_rate",
        _REPORTED,
        "unknown INAIL rate of the position: the rate the sector sets by law "
        "for the category applies; without one no premium is accrued and the "
        "run has a missing_fact inail_rate blocker on the employer cost only; "
        "InailCoverage.NOT_APPLICABLE states that no premium is owed; "
        "InailCoverage.STATE_MANAGED also identifies the State injury payer",
    ),
    "EmployerProfile.licensed_beds": requires_fact(
        "base_salary",
        "employer.licensed_beds",
        _REPORTED,
        "no bed count assumed; a declared profile whose grade depends on it "
        "requires its establishment's certified number of beds",
    ),
    "EmployerProfile.options": requires_fact(
        "sunday_holiday",
        "employer.options",
        _REPORTED,
        "an option not named takes the default of the CCNL, which is then the "
        "fact; an option without a default is a missing_fact options blocker "
        "on the runs that read it (a patron saint holiday whose coincidence "
        "the clause would pay is left out; a pay element of an option without "
        "a choice is not paid); a CCNL reads only the options it declares",
    ),
    "EmployerProfile.territorial_shares": requires_fact(
        "territorial_supplement",
        "employer.territorial_shares",
        _REPORTED,
        "every element of the provincial table owed in full; an element the "
        "CCNL owes on a condition of the employer carries a non-blocking "
        "territorial_condition_unstated notice naming the condition",
    ),
    "EmployerProfile.second_level_elements": absence_is_fact("none agreed"),
    "EmployerProfile.second_level_rates": absence_is_fact(
        "none agreed: the CCNL bands price the work, or the event states it"
    ),
    "EmployerProfile.platform_presented_on": absence_is_fact("no platform presented"),
    "EmployerProfile.sickness_window_counting": absence_is_fact("each illness"),
    "SecondLevelElement.valid_until": absence_is_fact("in force, no end"),
    "SecondLevelElement.levels": absence_is_fact("every level"),
    "SecondLevelElement.extra_months": absence_is_fact("paid on the extra months"),
    "SecondLevelElement.tfr_relevant": absence_is_fact("in the TFR base"),
    "SecondLevelElement.apprenticeship_pct": absence_is_fact("paid in full"),
    "SecondLevelRate.valid_until": absence_is_fact("in force, no end"),
    "SecondLevelRate.levels": absence_is_fact("every level"),
    "SecondLevelRate.hours_paid_apart": absence_is_fact(
        "the hours are in the monthly pay; a public holiday worked is a fact "
        "of the agreement the rate states"
    ),
    "EmployerProfile.solidarity_fund_covered": requires_fact(
        "inps_employer",
        "employer.solidarity_fund_covered",
        _REPORTED,
        "unknown coverage: the ordinary contribution of a fund requiring "
        "employer-specific eligibility is withheld, with a missing_fact "
        "solidarity_fund_covered blocker; false means no contribution",
    ),
    "EmployerProfile.extra_legem_fund_member": requires_fact(
        "sickness",
        "employer.extra_legem_fund_member",
        _REPORTED,
        "unknown membership: on a CCNL whose sickness integration a cassa "
        "extra legem pays for its members, the employer pays none and the "
        "sick days it covers have a missing_fact extra_legem_fund_member "
        "blocker; false, or a cassa only a province can name: the employer pays",
    ),
    "EmployerProfile.contractual_funds": requires_fact(
        "contractual_funds",
        "employer.contractual_funds",
        _REPORTED,
        "unknown funds: on a CCNL that owes health or bilateral funds for "
        "every worker, their shares and the elemento distinto owed instead "
        "are left out and the run has a missing_fact contractual_funds "
        "blocker; an empty set states that the employer pays none",
    ),
    "Employment.contribution_exemption": absence_is_fact(
        "no exemption of the employer contributions: the employer applies one "
        "only once INPS admits the hire"
    ),
    "ContributionExemption.share": absence_is_fact(
        "the whole contributions: 1 for every measure; young and zes take 0.7 "
        "without a net headcount growth, which the employer states"
    ),
    "ContributionExemption.territorial": absence_is_fact("the national cap and code"),
    "Employment.mothers_exemption": absence_is_fact("no exemption of the IVS share"),
    "Employment.type_b_disadvantaged": absence_is_fact(
        "not a disadvantaged worker of a type-B social cooperative"
    ),
    "Employment.type_b_detainee": absence_is_fact("not a detainee or internee"),
    "Employment.service_lodging": requires_fact(
        "fringe_benefit",
        "employment.service_lodging",
        _REPORTED,
        "unknown service lodging of a porter who has one (Portieri A2, A4, A7, "
        "A9): the TFR counts the central heating value and the run has a "
        "non-blocking service_lodging notice, without the fringe benefit",
    ),
    "ServiceLodging.cadastral_income": requires_fact(
        "fringe_benefit",
        "employment.service_lodging",
        _REPORTED,
        "unknown rendita catastale: no fringe benefit of the lodging, with a "
        "non-blocking service_lodging notice",
    ),
    "ServiceLodging.employer_expenses": requires_fact(
        "fringe_benefit",
        "employment.service_lodging",
        _REPORTED,
        "unknown expenses of the lodging the employer bears: no fringe "
        "benefit of the lodging, with a non-blocking service_lodging notice",
    ),
    "ServiceLodging.heating_months": requires_fact(
        "base_salary",
        "employment.service_lodging",
        _REPORTED,
        "unknown heating period: an unheated lodging or a non-resident "
        "substitute is paid no heating substitute, with a non-blocking "
        "service_lodging notice",
    ),
    "ServiceLodging.autonomous_heating_refund": requires_fact(
        "base_salary",
        "employment.service_lodging",
        _REPORTED,
        "unknown refund of an autonomous heating: none is paid, with a "
        "non-blocking service_lodging notice",
    ),
    "ServiceLodging.energy_substitute": requires_fact(
        "base_salary",
        "employment.service_lodging",
        _REPORTED,
        "unknown value of 40 kWh of a non-resident substitute: none is paid, "
        "with a non-blocking service_lodging notice",
    ),
    "ServiceLodging.lodging_from": absence_is_fact(
        "the worker takes the lodging from the hire (art. 33 c. 2 needs an "
        "agreement to defer it)"
    ),
    "ServiceLodging.non_resident_rooms": absence_is_fact(
        "the worker lives in the lodging, not a non-resident substitute"
    ),
    "ServiceLodging.rent_paid": absence_is_fact(
        "the worker pays nothing: the lodging is free (Portieri art. 119 c. 1 lett. e)"
    ),
    "ContributionExemption.made_permanent": absence_is_fact("a new hire"),
    "PriorYearTaxFacts.pay_above_ccnl": requires_fact(
        "base_salary",
        "prior_year.pay_above_ccnl",
        _REPORTED,
        "unknown pay above the CCNL of the year before: the elemento "
        "perequativo reads the individual elements, with a missing_fact "
        "pay_above_ccnl when the element is owed",
    ),
    "PriorYearTaxFacts.unpaid_absence_days": requires_fact(
        "base_salary",
        "prior_year.unpaid_absence_days",
        _REPORTED,
        "unknown unpaid absence of the year before: an element paid in "
        "proportion to the days worked (Turismo art. 13 c. 5) counts every "
        "day of employment, with a missing_fact unpaid_absence_days when the "
        "element is owed",
    ),
    "PriorYearTaxFacts.unprotected_absence_months": requires_fact(
        "base_salary",
        "prior_year.unprotected_absence_months",
        _REPORTED,
        "unknown months lost to an unprotected absence: an element paid by the "
        "months worked in the year before (Telecomunicazioni art. 56 c. 3) counts "
        "them all, with a provisional notice when the element is owed",
    ),
    "Employment.weekly_shifts": requires_fact(
        "leave",
        "employment.weekly_shifts",
        FactEnforcement.PENDING,
        "unknown number of weekly shifts: a PAR supplement from 18 or 21 shifts "
        "is not credited and the balance is inexact",
    ),
}
