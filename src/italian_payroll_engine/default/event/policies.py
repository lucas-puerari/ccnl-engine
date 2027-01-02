"""Defaults of the work events of :mod:`italian_payroll_engine.events`."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.event.board.policies import BOARD_DEFAULTS
from italian_payroll_engine.default.event.fine.policies import FINE_DEFAULTS
from italian_payroll_engine.default.event.fund.policies import FUND_DEFAULTS
from italian_payroll_engine.default.event.hardship.policies import HARDSHIP_DEFAULTS
from italian_payroll_engine.default.event.leave.policies import LEAVE_DEFAULTS
from italian_payroll_engine.default.event.medical.policies import MEDICAL_DEFAULTS
from italian_payroll_engine.default.event.overtime.policies import (
    FROM_CCNL,
    OCCASIONAL,
    OVERTIME_DEFAULTS,
    third_shift_week,
)
from italian_payroll_engine.default.event.parental.policies import PARENTAL_DEFAULTS
from italian_payroll_engine.default.event.sickness.policies import SICKNESS_DEFAULTS
from italian_payroll_engine.default.event.travel.policies import TRAVEL_DEFAULTS
from italian_payroll_engine.default.models import (
    FactEnforcement,
    absence_is_fact,
    requires_fact,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["EVENT_DEFAULTS"]

_SERVICE = "chooses the band of a CCNL whose bands differ by the service"

#: The turns of a supplement event, read only by a band paid per turn.
_TURNS = "no turns: a band paid per turn (scuola Tabella E1.8) rejects the event"
_SUPPLEMENT_HOURS = (
    "read only without supplement_amount, which then requires it to derive "
    "the CCNL supplement"
)

#: Classification of each defaulted field of the work events.
EVENT_DEFAULTS: Mapping[str, FieldDefault] = {
    **OVERTIME_DEFAULTS,
    **MEDICAL_DEFAULTS,
    "AbsenceEvent.end_date": absence_is_fact("a one-day absence"),
    "AbsenceEvent.ria_monthly": absence_is_fact(
        "individual seniority pay is not stated; the named suspension issues a notice"
    ),
    "AbsenceEvent.contract_month_hours": absence_is_fact(
        "contractual hours are unknown for a clause that divides by month hours"
    ),
    "AbsenceEvent.listed_annual_pay": absence_is_fact(
        "listed annual earnings are unknown for a clause that divides that pay"
    ),
    "AbsenceEvent.hourly_rate": absence_is_fact(FROM_CCNL),
    "AbsenceEvent.working_days": absence_is_fact(
        "an absence of hours; a CCNL that deducts whole days then needs the "
        "caller's hourly_rate"
    ),
    "NightShiftEvent.supplement_amount": absence_is_fact(FROM_CCNL),
    "NightShiftEvent.hours": absence_is_fact(_SUPPLEMENT_HOURS),
    "NightShiftEvent.before_22": absence_is_fact("night hours from 22:00"),
    "NightShiftEvent.shifts": absence_is_fact(_TURNS),
    "NightShiftEvent.service": absence_is_fact(_SERVICE),
    "NightShiftEvent.regular": absence_is_fact(OCCASIONAL),
    "NightShiftEvent.third_shift_week": third_shift_week("night_work"),
    "HolidayWorkEvent.supplement_amount": absence_is_fact(FROM_CCNL),
    "HolidayWorkEvent.service": absence_is_fact(_SERVICE),
    "HolidayWorkEvent.regular": absence_is_fact(OCCASIONAL),
    "HolidayWorkEvent.third_shift_week": third_shift_week("holiday_work"),
    "HolidayWorkEvent.hours": absence_is_fact(_SUPPLEMENT_HOURS),
    "HolidayWorkEvent.unrested_hours": absence_is_fact(
        "no earlier holiday hours reported for cash settlement after the rest deadline"
    ),
    "HolidayWorkEvent.shifts": absence_is_fact(_TURNS),
    "ShiftWorkEvent.shifts": absence_is_fact(_TURNS),
    "ShiftWorkEvent.regular": absence_is_fact("regular work, as a rota makes it"),
    "HolidayWorkEvent.kind": absence_is_fact(
        "work on a public holiday; a Sunday, rest day or compensatory rest is "
        "a fact of the timesheet the event records"
    ),
    "HolidayWorkEvent.in_periodic_shift": requires_fact(
        "holiday_work",
        "event.in_periodic_shift",
        FactEnforcement.REPORTED,
        "unknown turnista (rotating-shift worker) status: only a CCNL band "
        "excluding shift workers requires it when deriving its supplement; "
        "other bands do not, regardless of the turn of these particular hours",
    ),
    "ShiftWorkEvent.supplement_amount": absence_is_fact(FROM_CCNL),
    "ShiftWorkEvent.hours": absence_is_fact(_SUPPLEMENT_HOURS),
    "ShiftWorkEvent.service": absence_is_fact(
        "read only without supplement_amount, on a CCNL whose shift bands "
        "differ by the rotation, which then requires it to choose the band"
    ),
    "ShiftWorkEvent.kind": absence_is_fact(
        "read only without supplement_amount, which then requires it to "
        "choose the CCNL shift band"
    ),
    "AbsenceEvent.reason": requires_fact(
        "absence",
        "event.reason",
        FactEnforcement.REPORTED,
        "an unpaid absence: a holiday in it is paid, with a provisional "
        "holiday_absence_reason_unstated notice when a suspension takes it",
    ),
    "AbsenceEvent.suspends_accrual": requires_fact(
        "absence",
        "event.suspends_accrual",
        FactEnforcement.REPORTED,
        "unknown suspension: the days count as accruing, and a rateo of an "
        "extra month they could change has a missing_fact suspends_accrual "
        "blocker",
    ),
    "AbsenceEvent.no_pay_due": requires_fact(
        "absence",
        "event.no_pay_due",
        FactEnforcement.REPORTED,
        "unknown pay of the days: they stay in the days of the art. 13 TUIR "
        "deductions, and a withholding run has a missing_fact no_pay_due "
        "blocker",
    ),
    "ReinstatementBackpayEvent.already_paid": absence_is_fact(
        "unknown prior payment: the event posts nothing and reports a notice"
    ),
    "ReinstatementBackpayEvent.separate_tax_rate": absence_is_fact(
        "use the prior-year tax facts when available"
    ),
    "ReinstatementBackpayEvent.unused_deductions": absence_is_fact(
        "unknown deductions: separate tax reports the missing fact"
    ),
    "ArrearsEvent.reference_period": requires_fact(
        "contract_renewal_arrears",
        "event.reference_period",
        FactEnforcement.REPORTED,
        "unknown reference year: separate or ordinary taxation (art. 17 c. 1 "
        "lett. b TUIR) is undetermined, with a blocker",
    ),
    "ArrearsEvent.separate_tax_rate": absence_is_fact(
        "no rate from the caller: use the same run's TFR rate for termination "
        "awards, or PriorYearTaxFacts.net_income_biennio for other separately "
        "taxed arrears"
    ),
    "ArrearsEvent.on_termination": absence_is_fact(
        "renewal arrears, taxed by their year, not a sum paid once at the end"
    ),
    "ArrearsEvent.in_tfr_base": absence_is_fact("in the TFR base (art. 2120 c.c.)"),
    "ArrearsEvent.recover_overpayment": absence_is_fact(
        "ordinary positive arrears unless a prior gross overpayment is stated"
    ),
    "ArrearsEvent.unused_deductions": requires_fact(
        "contract_renewal_arrears",
        "event.unused_deductions",
        FactEnforcement.REPORTED,
        "unknown unused deductions: the separate tax is not reduced (art. 21 "
        "c. 4 TUIR), with a missing_fact unused_deductions blocker",
    ),
    # The fact the arrears rate is computed from, with the event that reads it.
    "PriorYearTaxFacts.special_supplement_requested": absence_is_fact(
        "no written request (L. 199/2025 art. 1 c. 20): no supplement is paid"
    ),
    "PriorYearTaxFacts.arrears_unused_deductions": requires_fact(
        "contract_renewal_arrears",
        "prior_year.arrears_unused_deductions",
        FactEnforcement.REPORTED,
        "undeclared unused deductions: the una tantum of earlier years is not "
        "reduced (art. 21 c. 4 TUIR), with a missing_fact unused_deductions blocker",
    ),
    "PriorYearTaxFacts.net_income_biennio": requires_fact(
        "contract_renewal_arrears",
        "prior_year.net_income_biennio",
        FactEnforcement.REPORTED,
        "unknown income of the two years before: arrears of an earlier year "
        "without a caller rate have no separate tax, with a blocker",
    ),
    "BonusEvent.tfr_relevant": absence_is_fact("left to the CCNL, or out"),
    "BonusEvent.positive_rating_mean": absence_is_fact(
        "no certified selection for the contractual top-rating premium"
    ),
    "BonusEvent.local_rating_premium": absence_is_fact(
        "no higher locally certified payment than the binding national floor"
    ),
    "BonusEvent.support_contributions_due": absence_is_fact(
        "unneeded for ordinary bonuses; a bilateral fund award must state its "
        "contribution treatment"
    ),
    "BonusEvent.project_pay": absence_is_fact(
        "an undesignated bonus is not an annual project payment"
    ),
    "BonusEvent.kind": absence_is_fact(
        "an ordinary bonus taxed as income; a preferential kind is declared"
    ),
    "BonusEvent.agreement_signed_on": requires_fact(
        "rinnovo_substitute_tax",
        "event.agreement_signed_on",
        FactEnforcement.REPORTED,
        "unknown signing date: the renewal regime is undetermined, with a blocker",
    ),
    "OvertimeEvent.multiplier": absence_is_fact("the CCNL band multiplier"),
    "OvertimeEvent.kind": absence_is_fact(
        "weekday overtime; a night or holiday band is a fact of the timesheet "
        "the event records"
    ),
    "SickLeaveEvent.sick_days": absence_is_fact("one day of the caller's amount"),
    "SickLeaveEvent.waiting_period_days": absence_is_fact("no waiting day deducted"),
    "SicknessEpisode.relapse_of": absence_is_fact("a new episode, not a relapse"),
    "StandbyEvent.calls": absence_is_fact(
        "no call followed by an intervention; each is a fact of the standby log"
    ),
    "StandbyEvent.travel_hours": requires_fact(
        "standby",
        "event.travel_hours",
        FactEnforcement.REPORTED,
        "calls without their hours of travel, for a CCNL that pays them "
        "(Federmeccanica art. 6: 85% of the hour): the run has a missing_fact "
        "travel_hours blocker; other CCNLs do not read them",
    ),
    "TfrAdvanceEvent.amount": absence_is_fact("the advance is the run's own quota"),
    "TerminationTFREvent.amount": absence_is_fact(
        "the engine computes the TFR due: the fund, the quotas of the year and "
        "the revaluation (art. 2120 c.c.)"
    ),
    "TerminationTFREvent.separate_tax_rate": absence_is_fact(
        "the engine computes the average rate of the reference income (art. 19 "
        "c. 1 TUIR)"
    ),
    **TRAVEL_DEFAULTS,
    **BOARD_DEFAULTS,
    **FINE_DEFAULTS,
    **FUND_DEFAULTS,
    **HARDSHIP_DEFAULTS,
    "SicknessEpisode.hospital_stays": requires_fact(
        "sickness",
        "event.hospital_stays",
        FactEnforcement.REPORTED,
        "unknown hospital stays: the reduced days of a CCNL that pays long "
        "stays in full are paid reduced, with a provisional "
        "sickness_hospital_stays_unknown issue; when a CCNL excludes stays "
        "from both rolling counts, unknown stays leave ordinary counts in "
        "place with the same provisional missing-fact issue; a CCNL that "
        "pays a share on the days of a stay pays none, with the same issue",
    ),
    "SicknessEpisode.inps_base": requires_fact(
        "sickness",
        "event.inps_base",
        FactEnforcement.REPORTED,
        "unknown pay of the month before the illness: the INPS share is "
        "computed on the CCNL daily quota, with a missing_fact inps_base "
        "blocker",
    ),
    "InpsSicknessBase.paid_days": requires_fact(
        "sickness",
        "event.inps_base.paid_days",
        FactEnforcement.REPORTED,
        "an impiegato who worked the whole month before the illness; an "
        "operaio divides by the days, so without them the INPS share is "
        "computed on the CCNL daily quota, with a missing_fact inps_base "
        "blocker",
    ),
    "InpsSicknessBase.full_month_pay": requires_fact(
        "sickness",
        "event.inps_base.full_month_pay",
        FactEnforcement.REPORTED,
        "a month worked in full; an impiegato who did not work it all needs "
        "the pay of a whole month, so without it the INPS share is computed "
        "on the CCNL daily quota, with a missing_fact inps_base blocker",
    ),
    "MaternityLeaveEvent.maternity_base_pay": requires_fact(
        "maternity_leave",
        "event.maternity_base_pay",
        FactEnforcement.REPORTED,
        "unknown pay of the month before the leave: the indemnity is computed "
        "on the pay of the run, with a missing_fact maternity_base_pay "
        "blocker",
    ),
    "ParentalLeaveEvent.parental_base_pay": requires_fact(
        "parental_leave",
        "event.parental_base_pay",
        FactEnforcement.REPORTED,
        "Unknown previous-month pay: the run's pay is used provisionally.",
    ),
    "ParentalLeaveEvent.topped_up_days_before": requires_fact(
        "parental_leave",
        "event.topped_up_days_before",
        FactEnforcement.REPORTED,
        "Unknown prior supplemented days block the CCNL top-up.",
    ),
    "ParentalLeaveEvent.protection_ended_on": requires_fact(
        "parental_leave",
        "event.protection_ended_on",
        FactEnforcement.REPORTED,
        "Unknown protected leave end may change the enhanced INPS months.",
    ),
    "DisabilityPermitEvent.hours": absence_is_fact(
        "permits taken as whole days only; hours of permit are a fact of the "
        "timesheet the event records"
    ),
    "ParentalLeaveEvent.single_parent": absence_is_fact("sole parent status"),
    "HourlyParentalLeaveEvent.parental_base_pay": requires_fact(
        "parental_leave",
        "event.parental_base_pay",
        FactEnforcement.REPORTED,
        "unknown pay of the month before the leave: the indemnity is computed "
        "on the pay of the run, with a missing_fact parental_base_pay blocker",
    ),
    "HourlyParentalLeaveEvent.topped_up_days_before": requires_fact(
        "parental_leave",
        "event.topped_up_days_before",
        FactEnforcement.REPORTED,
        "Unknown prior equivalent days block the hourly CCNL top-up.",
    ),
    "HourlyParentalLeaveEvent.protection_ended_on": requires_fact(
        "parental_leave",
        "event.protection_ended_on",
        FactEnforcement.REPORTED,
        "unknown end of the maternity or paternity leave: the days are paid "
        "on the months at 80% the birth day gives, with a missing_fact "
        "protection_ended_on blocker when the end could give more",
    ),
    "HourlyParentalLeaveEvent.single_parent": absence_is_fact(
        "two parents; a sole parent is a fact of the family the event records"
    ),
    "ExtraordinaryLeaveEvent.last_fixed_pay": requires_fact(
        "extraordinary_leave",
        "event.last_fixed_pay",
        FactEnforcement.REPORTED,
        "unknown last pay before the leave: the indemnity is computed on the "
        "monthly pay of the run, with a missing_fact last_fixed_pay blocker",
    ),
    "ExtraordinaryLeaveEvent.last_month_paid_days": requires_fact(
        "extraordinary_leave",
        "event.last_month_paid_days",
        FactEnforcement.REPORTED,
        "unknown paid days: a vertical or mixed part time is paid on the "
        "full-time measure, with a provisional extraordinary_paid_days_unknown "
        "issue",
    ),
    **LEAVE_DEFAULTS,
    **SICKNESS_DEFAULTS,
    **PARENTAL_DEFAULTS,
}
