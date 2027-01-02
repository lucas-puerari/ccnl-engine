"""Default policies for facts supplied for one payroll period."""

from italian_payroll_engine.default.models import (
    FactEnforcement,
    FieldDefault,
    absence_is_fact,
    requires_fact,
)

_PERIOD_REPORTED = FactEnforcement.REPORTED
_PERIOD_REQUIREMENT = FactEnforcement.REQUIREMENT

PERIOD_FACT_DEFAULTS: dict[str, FieldDefault] = {
    "TerminationTFREvent.eligible_death_survivor": requires_fact(
        "termination_tfr",
        "events.eligible_death_survivor",
        _PERIOD_REPORTED,
        "unknown recipient eligibility on a death before the contractual "
        "minimum service: pay ordinary TFR and notice, with a provisional "
        "nonblocking notice; false pays ordinary amounts; true pays the "
        "conventional minimum to the surviving spouse or dependent minor "
        "child already living with the worker; other agreements ignore it",
    ),
    "PeriodFacts.ordinary_hours_worked": requires_fact(
        "pension_fund_contribution",
        "facts.ordinary_hours_worked",
        _PERIOD_REPORTED,
        "unknown hours: the pay of a worker a CCNL pays by the hour "
        "(hourly_pay) and the Prevedi contractual contribution of an operaio "
        "of the building CCNLs are left out, with a missing_fact "
        "ordinary_hours_worked blocker; a CCNL that counts the month from the "
        "calendar (hourly_pay.month) pays those hours, with a notice; other "
        "CCNLs do not read it",
    ),
    "PeriodFacts.earlier_ordinary_hours": requires_fact(
        "pension_fund_contribution",
        "facts.earlier_ordinary_hours",
        _PERIOD_REPORTED,
        "unknown hours of the earlier months of an operaio of the building "
        "CCNLs hired from 1 October 2025: the Prevedi contribution of the first "
        "four months, or the sum paid in its place at the end of an employment "
        "of up to three, is left out with a missing_fact earlier_ordinary_hours "
        "blocker; no other run reads them",
    ),
    "ContributableHours.services": requires_fact(
        "base_salary",
        "facts.ordinary_hours_worked.services",
        _PERIOD_REPORTED,
        "the hours are not split by service: a worker paid by an hourly rate "
        "with a minimum per service (Turismo extra, art. 155 c. 3) has the "
        "missing_fact ordinary_hours_worked blocker in a month with hours; "
        "other workers do not read it",
    ),
    "ContributableHours.at_levels": absence_is_fact(
        "every hour of the month was worked at the level of the employment"
    ),
    "PeriodFacts.commission": absence_is_fact(
        "no sign that the worker is paid by commission; a month with "
        "commissions or an operatore di vendita is checked field by field"
    ),
    "PeriodFacts.thirteenth_reduced_ratei": requires_fact(
        "base_salary",
        "facts.thirteenth_reduced_ratei",
        _PERIOD_REPORTED,
        "earlier months' reduced-pay ratei are not known to a standalone "
        "thirteenth run; pay the days stated and report the missing history "
        "without blocking the certain amount",
    ),
    "PeriodFacts.thirteenth_shift_months": requires_fact(
        "base_salary",
        "facts.thirteenth_shift_months",
        _PERIOD_REPORTED,
        "unknown months on shifts: a tredicesima, or its twelfths at the end, with an "
        "average shift premium in it (Chimica art. 10) takes every matured month, with "
        "a provisional thirteenth_shift_months notice; no other run reads them",
    ),
    "PeriodFacts.ferie_shift_share": requires_fact(
        "base_salary",
        "facts.ferie_shift_share",
        _PERIOD_REPORTED,
        "unknown part of the year on shifts: the ferie of a CCNL that counts the "
        "premium in them by twelfths (Tessile-moda artigianato arts. 43 and 46) hold "
        "it whole, with a provisional ferie_shift_share notice; no other run reads it",
    ),
    "PeriodFacts.fourteenth_shift_months": requires_fact(
        "base_salary",
        "facts.fourteenth_shift_months",
        _PERIOD_REPORTED,
        "unknown months on shifts: a quattordicesima, or its twelfths at the end, with "
        "a monthly shift indemnity in it (Lubrificanti e GPL artt. 9/10) takes "
        "every matured month, with a provisional fourteenth_shift_months notice; no "
        "other run reads them",
    ),
    "CommissionFacts.fixed_part": requires_fact(
        "base_salary",
        "facts.commission.fixed_part",
        _PERIOD_REPORTED,
        "a month with commissions of a CCNL with a commission minimum (Commercio "
        "art. 221) raises MissingRequiredFactError without it; a CCNL without "
        "one rejects it",
    ),
    "CommissionFacts.flat_mission_monthly": absence_is_fact(
        "no flat mission payment, which the thirteenth counts in part for the "
        "bank staff in service in November 1999 (ABI art. 51 c. 4)"
    ),
    "CommissionFacts.twelve_month_average": requires_fact(
        "base_salary",
        "twelve_month_average",
        _PERIOD_REPORTED,
        "an institute on the average of twelve months (quattordicesima, "
        "paid absences, a holiday on a Sunday, residual leave; for an "
        "operatore di vendita every one) of a worker paid by commission "
        "pays the fixed part only, with a missing_fact "
        "twelve_month_average blocker; zero is none; a CCNL without the "
        "clause rejects it",
    ),
    "CommissionFacts.year_average": requires_fact(
        "base_salary",
        "year_average",
        _PERIOD_REPORTED,
        "the tredicesima and its ratei of a worker paid by commission "
        "pays the fixed part only, with a missing_fact "
        "year_average blocker; zero is none; a CCNL without "
        "the clause rejects it",
    ),
    "CommissionFacts.leave_amount": requires_fact(
        "leave",
        "leave_amount",
        _PERIOD_REPORTED,
        "a month with ferie of a worker paid by commission pays the "
        "fixed part only, with a missing_fact leave_amount "
        "blocker; zero is none; a CCNL without the clause rejects it",
    ),
    "CommissionFacts.notice_average": requires_fact(
        "termination_notice",
        "notice_average",
        _PERIOD_REPORTED,
        "the indemnity in place of the notice of a worker paid by "
        "commission pays the fixed part only, with a missing_fact "
        "notice_average blocker; where the notice alone holds an average (Sanità "
        "privata art. 72) the notice is notice_variable_average_unstated and does "
        "not block; zero is none; a CCNL without either clause rejects it",
    ),
    "CommissionFacts.half_year_average": requires_fact(
        "overtime",
        "half_year_average",
        _PERIOD_REPORTED,
        "overtime or night hours of a worker paid by "
        "commission pays the fixed part only, with a missing_fact "
        "half_year_average blocker; zero is none; a CCNL "
        "without the clause rejects it",
    ),
    "PeriodFacts.agreed_diaria_average": requires_fact(
        "base_salary",
        "facts.agreed_diaria_average",
        _PERIOD_REPORTED,
        "unknown average diaria fissa of a level whose agreed diaria is pay in "
        "part (Commercio, operatori di vendita): an extra month, a month with "
        "ferie, paid permits, sickness, injury, maternity or gender-violence leave "
        "and the run that closes the employment pay none of it, with a provisional "
        "agreed_diaria_average notice that does not block; "
        "zero states no diaria fissa; a level without one rejects an average",
    ),
    "PeriodFacts.agreed_diaria_days": requires_fact(
        "base_salary",
        "facts.agreed_diaria_days",
        _PERIOD_REPORTED,
        "unknown paid days without the diaria that no event states (the weekday "
        "holidays, the union permits): a regular run with an average diaria pays "
        "none of them, with a provisional agreed_diaria_days notice that does "
        "not block; a level without an agreed diaria rejects days",
    ),
    "PeriodFacts.shift_premium_average": requires_fact(
        "base_salary",
        "facts.shift_premium_average",
        _PERIOD_REPORTED,
        "unknown average monthly premium of the regular shifts: a CCNL whose "
        "normal pay holds it (Unimatica arts. 114 and 115) pays none in the "
        "tredicesima, its ratei, the sickness, injury, maternity, notice, "
        "holidays on a Sunday and residual leave, with a missing_fact "
        "shift_premium_average blocker for a worker whose shifts are known not to "
        "be occasional; zero is none; a CCNL without the clause rejects an average",
    ),
    "PeriodFacts.supplementary_average": requires_fact(
        "base_salary",
        "facts.supplementary_average",
        _PERIOD_REPORTED,
        "unknown monthly plain pay of supplementary hours settled later under "
        "ASSIV art. 61: None adds nothing; zero states none; with the clause "
        "the stated average enters both extra months and paid or residual ferie; "
        "without the clause a stated average is rejected",
    ),
    "PeriodFacts.prior_year_work_allowances": requires_fact(
        "leave",
        "facts.prior_year_work_allowances",
        _PERIOD_REPORTED,
        "unknown allowances of the year before that a CCNL pays on the ferie "
        "(Funzioni locali 2025-2027 art. 30 c. 1-bis, Funzioni centrali 2025-2027 "
        "art. 21 c. 1-bis, from 2027): a run with ferie pays none, with "
        "a provisional prior_year_work_allowances notice that does not block; zero "
        "states none; a CCNL without the clause rejects a total",
    ),
    "PeriodFacts.thirteenth_presence_average": requires_fact(
        "base_salary",
        "facts.thirteenth_presence_average",
        _PERIOD_REPORTED,
        "unknown monthly average of actual GPG night and risk allowances: a "
        "thirteenth or its termination twelfths pays none with a missing_fact "
        "thirteenth_presence_average blocker; zero states none; administrative "
        "staff do not qualify; state Employment.roles when unknown",
    ),
    "PeriodFacts.piecework_hourly_average": requires_fact(
        "piecework",
        "facts.piecework_hourly_average",
        _PERIOD_REPORTED,
        "unknown average profit of a worker paid by piecework: a month with a "
        "sickness, an injury or a protected leave pays none of it, with a "
        "provisional piecework_hourly_average notice that does not block; zero "
        "states none; a CCNL without piecework rejects an average",
    ),
    "PeriodFacts.service_percentage_pay": requires_fact(
        "base_salary",
        "facts.service_percentage_pay",
        _PERIOD_REPORTED,
        "unknown percentage of service: the pay of the month of a worker paid "
        "by it (Pubblici esercizi, role percentualista) is left out, with a "
        "missing_fact service_percentage_pay blocker; zero is a month without "
        "percentage; for any other worker a stated amount is rejected",
    ),
    "PeriodFacts.home_work": requires_fact(
        "base_salary",
        "facts.home_work",
        _PERIOD_REPORTED,
        "unknown pay by the piecework tariffs: the pay of the month of a home "
        "worker (Comunicazione art. 54, role lavorante_a_domicilio) is left out, "
        "with a missing_fact home_work blocker; a tariff_pay of zero is a month "
        "without work; for any other worker a stated pay is rejected",
    ),
    "HomeWorkFacts.ern_tariff_pay": requires_fact(
        "pension_fund_contribution",
        "facts.home_work.ern_tariff_pay",
        _PERIOD_REPORTED,
        "the ERN-only portion of the full piecework tariff is a separately "
        "reported amount for an enrolled home worker first insured before "
        "28 April 1993; without it the fund contribution cannot be computed "
        "and the request is rejected; it cannot exceed tariff_pay",
    ),
    "HomeWorkFacts.tariff_minutes": absence_is_fact(
        "no additional measured minutes beyond the stated tariff pay"
    ),
    "HomeWorkFacts.piecework_share": absence_is_fact(
        "no additional piecework percentage for measured minutes"
    ),
    "HomeWorkFacts.daily_ancillary": absence_is_fact(
        "no additional ancillary payment for measured minutes"
    ),
    "PeriodFacts.solidarity_lost_tfr_pay": absence_is_fact(
        "no TFR-relevant pay lost to a solidarity agreement in the period"
    ),
    "HomeWorkFacts.measured_hours": requires_fact(
        "base_salary",
        "facts.home_work.measured_hours",
        _PERIOD_REPORTED,
        "unknown hours of the measured times: a CCNL with a minimum gain over "
        "the inside worker (Comunicazione art. 54 point 6 a) pays the tariffs "
        "without comparing them, with a missing_fact measured_hours blocker; a "
        "CCNL without one does not read them",
    ),
    "HomeWorkFacts.night_hours": absence_is_fact(
        "zero indispensable night hours on the home worker's job"
    ),
    "HomeWorkFacts.holiday_hours": absence_is_fact(
        "zero indispensable holiday hours outside night on the home worker's job"
    ),
    "HomeWorkFacts.night_holiday_hours": absence_is_fact(
        "zero indispensable hours both at night and on a holiday"
    ),
    "PeriodFacts.hourly_pay_elements": requires_fact(
        "leave",
        "facts.hourly_pay_elements",
        _PERIOD_REPORTED,
        "unknown additional hourly remuneration: when a CCNL includes hourly "
        "elements in the pay of permits expiring at their deadline, the "
        "payout is blocked by missing_fact hourly_pay_elements; state zero "
        "to confirm no additional hourly elements. Monthly remuneration "
        "already included in monthly pay must not be repeated. A worker paid "
        "by a national all-inclusive hourly rate (Turismo extra) is paid that "
        "rate without it, with a non-blocking hourly_rate_elements_unknown "
        "notice; the elements of a territorial agreement add to the rate. "
        "The Confapi former-operai holiday hours and annual payment add the "
        "stated elements to the hourly value, none when unstated",
    ),
    "PeriodFacts.paid_holiday_days": requires_fact(
        "base_salary",
        "facts.paid_holiday_days",
        _PERIOD_REPORTED,
        "unknown eligible paid holiday days: an hourly worker covered by a "
        "CCNL holiday-hours rule has an incomplete base_salary amount and a "
        "reported missing_fact paid_holiday_days issue; state zero to confirm "
        "none. The caller resolves local patron saint dates, employment and "
        "suspension eligibility; no holiday calendar or date is inferred. "
        "For vertical or mixed part time, the count must reflect the agreed "
        "work pattern and eligible days rather than assume every holiday is "
        "a scheduled workday",
    ),
    "PeriodFacts.contributable_hours": requires_fact(
        "inps_employee",
        "facts.contributable_hours",
        _PERIOD_REPORTED,
        "a domestic CCNL raises MissingRequiredFactError without it; other "
        "CCNLs do not read it",
    ),
    "PeriodFacts.presence_days": requires_fact(
        "base_salary",
        "facts.presence_days",
        _PERIOD_REPORTED,
        "unknown actual presence days: a regular run with a qualifying daily "
        "allowance leaves that earning out and reports a missing_fact "
        "presence_days blocker, and the INPS minimum of an operaio agricolo "
        "paid by the hour below the monthly bound is undetermined; zero "
        "states no days present",
    ),
    "PeriodFacts.annual_attendance": requires_fact(
        "base_salary",
        "facts.annual_attendance",
        _PERIOD_REPORTED,
        "unknown worked and protected day counts for an award in its due pay month, "
        "or for the award year running at the end of the employment",
    ),
    "PeriodFacts.qualifying_presence_days": requires_fact(
        "base_salary",
        "facts.qualifying_presence_days",
        _PERIOD_REPORTED,
        "unknown qualifying days by allowance code; an active rule needs its own "
        "certified count, zero when no days qualify",
    ),
    "PeriodFacts.cash_duty_days": requires_fact(
        "base_salary",
        "facts.cash_duty_days",
        _PERIOD_REPORTED,
        "unknown employer-certified cash-desk hours per day: an active ABI "
        "part-time duty role reports a missing_fact cash_duty_days blocker; "
        "an empty tuple states no cash-desk days",
    ),
    "PeriodFacts.site_presence_days": requires_fact(
        "base_salary",
        "facts.site_presence_days",
        _PERIOD_REPORTED,
        "unknown work-site presence days: only a worker qualifying for a "
        "site-based daily allowance has a missing_fact site_presence_days "
        "blocker; zero states no days at the site",
    ),
    "PeriodFacts.allowance_eligible_days": requires_fact(
        "base_salary",
        "facts.allowance_eligible_days",
        _PERIOD_REPORTED,
        "only an active allowance that counts contractually eligible days asks "
        "for this count; zero states that no days qualify",
    ),
    "PeriodFacts.agile_work_days": absence_is_fact(
        "no formally agile dates reported for the contractual claim check"
    ),
    "PeriodFacts.weekly_rest_days": absence_is_fact(
        "the regular weekly rest day applies to holiday coincidence"
    ),
    "PeriodFacts.holidays_as_permit": absence_is_fact(
        "no holiday taken as a permit: each is paid"
    ),
    "PeriodFacts.events": absence_is_fact("no work event in the period"),
    "PeriodFacts.foreign_service": absence_is_fact(
        "worker is not serving abroad unless stated"
    ),
    "PeriodFacts.foreign_iis_monthly": requires_fact(
        "personal_withholdings",
        "facts.foreign_iis_monthly",
        _PERIOD_REPORTED,
        "the personal historic monthly amount is needed for an overseas worker "
        "where the contract requires its deduction; unknown amount is noticed",
    ),
    "PeriodFacts.meal_voucher_count": absence_is_fact(
        "no vouchers issued when the count is omitted"
    ),
    "PeriodFacts.meal_voucher_cost": requires_fact(
        "personal_withholdings",
        "facts.meal_voucher_cost",
        _PERIOD_REPORTED,
        "unit voucher cost is unknown for the worker contribution",
    ),
    "PeriodFacts.standard_meal_cost": requires_fact(
        "personal_withholdings",
        "facts.standard_meal_cost",
        _PERIOD_REPORTED,
        "cost of the standard meal is unknown for the worker contribution",
    ),
    "PeriodFacts.annual_cap_salary": requires_fact(
        "base_salary",
        "facts.annual_cap_salary",
        _PERIOD_REPORTED,
        "certified annual salary is required for these designated payments",
    ),
    "PeriodFacts.qualifying_second_level_paid": requires_fact(
        "base_salary",
        "facts.qualifying_second_level_paid",
        _PERIOD_REPORTED,
        "the qualifying second-level amount is unknown; Uniontessile art. 12 ter "
        "pays the full entitlement with a non-blocking notice",
    ),
    "PeriodFacts.project_paid_ytd": requires_fact(
        "base_salary",
        "facts.project_paid_ytd",
        _PERIOD_REPORTED,
        "previously paid project bonuses of the year are unknown; designated "
        "project bonuses are not paid until the annual cap can be checked",
    ),
    "PeriodFacts.meal_benefit_days": requires_fact(
        "welfare",
        "facts.meal_benefit_days",
        _PERIOD_REPORTED,
        "unknown eligible electronic meal voucher days: on regular or termination "
        "runs of a CCNL with a daily meal rate and an employer with more than "
        "10 employees, the welfare amount is undetermined and a missing_fact "
        "meal_benefit_days blocker is reported; state zero to confirm none. "
        "The caller verifies the absence of a canteen, a lunch break or split "
        "shift, attendance excluding ineligible absences, electronic delivery "
        "and the applicable exemption limit; paper vouchers are not modelled",
    ),
    "PeriodFacts.regione": requires_fact(
        "addizionale_regionale",
        "facts.regione",
        _PERIOD_REQUIREMENT,
        "unknown residence: the regional surtax is not ruled out; a comune_belfiore "
        "the MEF list places in a province names it",
    ),
    "PeriodFacts.comune_belfiore": requires_fact(
        "addizionale_comunale",
        "facts.comune_belfiore",
        _PERIOD_REQUIREMENT,
        "unknown residence: the municipal surtax is not ruled out",
    ),
    "PeriodFacts.work_province": requires_fact(
        "territorial_supplement",
        "facts.work_province",
        _PERIOD_REPORTED,
        "unknown province of work: a CCNL that declares a territorial family "
        "pays no element of its provincial tables; a family with a table in "
        "every province (edilizia) reports a missing_fact work_province "
        "blocker, one with tables in some provinces only (the Veneto ERT of "
        "panificazione) a provisional work_province notice that does not "
        "block; the province is never guessed. Other CCNLs do not read it",
    ),
    "PeriodFacts.family_composition": requires_fact(
        "family_deductions",
        "facts.family_composition",
        _PERIOD_REQUIREMENT,
        "unknown family: the art. 12 TUIR deductions are not ruled out; an "
        "empty FamilyComposition states that there is no dependant",
    ),
    "CurrentYearTaxFacts.prior_employers": absence_is_fact(
        "no request under art. 23 c. 4 DPR 600/1973: the conguaglio takes in "
        "this employment alone"
    ),
    "CurrentYearTaxFacts.art15_expenses": absence_is_fact(
        "no art. 15 charge withheld or paid by the employer: the conguaglio "
        "deducts none"
    ),
    "ForeignTaxPaid.earlier": absence_is_fact(
        "foreign income of the tax year of the conguaglio, not of an earlier year"
    ),
}
