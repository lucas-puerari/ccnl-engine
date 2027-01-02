"""Defaults of the parental leave facts: income and local hourly agreement."""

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

_INCOME = (
    "unknown individual income of the parent: a day past the indemnified months "
    "(art. 34 c. 3 D.Lgs. 151/2001) is paid nothing, with a missing_fact "
    "individual_income blocker"
)

_PROLONGED = (
    "a leave of art. 32 D.Lgs. 151/2001; when the income condition leaves days "
    "unpaid, the parental_prolongation_unstated notice names the prolongation of "
    "art. 33"
)

_AGREEMENT = (
    "unknown company or territorial agreement on the leave by the hour: the run "
    "applies the criterion of art. 32 c. 1-ter D.Lgs. 151/2001, with a "
    "missing_fact local_hourly_agreement blocker"
)

_ENTRY = (
    "a child born to the parent, whose leave is counted from the birth; an "
    "adopted or fostered child's entry into the family is a fact the event "
    "records (art. 36 D.Lgs. 151/2001)"
)

PARENTAL_DEFAULTS: Mapping[str, FieldDefault] = {
    "MaternityLeaveEvent.first_day_of_leave": absence_is_fact(
        "the leave starts with this event; a CCNL that counts its top-up in "
        "months has a maternity_first_day_assumed notice when the event is shorter"
    ),
    "MaternityLeaveEvent.long_absence_after_birth": absence_is_fact(
        "an absence after the birth within the months of a CCNL that limits it: the "
        "top-up is paid with a maternity_absence_after_birth_assumed notice"
    ),
    "WorkInjuryEvent.inail_extra_months_pay": requires_fact(
        "workplace_injury",
        "event.inail_extra_months_pay",
        FactEnforcement.REPORTED,
        "no amount of the claim stated: the INAIL base holds a twelfth of the "
        "daily pay for each extra month of the CCNL",
    ),
    "WorkInjuryEvent.unjustified_absence_hours_before": absence_is_fact(
        "no unjustified absence in the month before; its hours, which cut the "
        "integration where the CCNL says so (Edilizia ANCE operai art. 27), are "
        "a fact the event records"
    ),
    "WorkInjuryEvent.disease_days_before": requires_fact(
        "workplace_injury",
        "event.disease_days_before",
        FactEnforcement.REPORTED,
        "an injury, paid to the recovery; past the days a CCNL keeps the job of an "
        "occupational disease (Edilizia Artigianato art. 28) the run has an "
        "occupational_disease_unstated notice",
    ),
    "WorkInjuryEvent.contractual_wage_by_year": requires_fact(
        "workplace_injury",
        "event.contractual_wage_by_year",
        FactEnforcement.REPORTED,
        "the tables of the CCNL and the provincial element of 1 February, where the "
        "top-up is of that wage (florovivaisti art. 62); with none in force on that "
        "day a missing_fact contractual_wage_by_year blocker; for conventional "
        "wages with no local table, omit the top-up and report the missing fact",
    ),
    "WorkInjuryEvent.serious_illness_kind": absence_is_fact(
        "No certified diagnosis extending the injury comporto was stated."
    ),
    "WorkInjuryEvent.inail_recognized": requires_fact(
        "workplace_injury",
        "event.inail_recognized",
        FactEnforcement.REPORTED,
        "No refusal by INAIL was stated: its indemnity is counted. A stated "
        "refusal has a non-blocking injury_refused_by_inail notice.",
    ),
    "WorkInjuryEvent.top_up_days_in_year": requires_fact(
        "workplace_injury",
        "event.top_up_days_in_year",
        FactEnforcement.REPORTED,
        "no earlier injury of the year topped up; a fixed-term worker who could pass "
        "the days of the year (florovivaisti art. 62: 45) has a missing_fact "
        "top_up_days_in_year blocker",
    ),
    "WorkInjuryEvent.prior_average_net_monthly_pay": absence_is_fact(
        "No alternative pay basis supplied: use current ordinary pay and issue "
        "a non-blocking notice when the contract calls for historical net pay."
    ),
    "WorkInjuryEvent.continuous_work_days_before": requires_fact(
        "workplace_injury",
        "event.continuous_work_days_before",
        FactEnforcement.REPORTED,
        "Do not top up a fixed-term injury that requires an uncertified work streak.",
    ),
    "WorkInjuryEvent.insurer_net_daily_pay": requires_fact(
        "workplace_injury",
        "event.insurer_net_daily_pay",
        FactEnforcement.REPORTED,
        "Without a certified net daily insurer base, report the estimate on the "
        "current contribution-net pay, including additional months where due.",
    ),
    "WorkInjuryEvent.direct_fund_payment": absence_is_fact(
        "No payment confirmed: do not offset the employer top-up; report a notice."
    ),
    "WorkInjuryEvent.direct_fund_days_by_year": absence_is_fact(
        "No days already paid by the fund for earlier injuries."
    ),
    "WorkInjuryEvent.inail_ferie_pay": requires_fact(
        "workplace_injury",
        "event.inail_ferie_pay",
        FactEnforcement.REPORTED,
        "unknown ferie in the INAIL base: the indemnity is of the monthly pay "
        "alone; a CCNL that withholds their part, or leaves it to the worker, "
        "has a missing_fact inail_ferie_pay notice",
    ),
    "MaternityLeaveEvent.variable_pay": absence_is_fact(
        "no variable pay in the CCNL top-up: the fixed monthly pay"
    ),
    "PaternityLeaveEvent.multiple_birth": absence_is_fact(
        "a single birth: INPS pays ten days (art. 27-bis D.Lgs. 151/2001)"
    ),
    "PaternityLeaveEvent.days_taken_before": absence_is_fact(
        "the event holds the whole leave: its days are the first of the birth, "
        "INPS paying the first ten (twenty for a multiple birth)"
    ),
    "ParentalLeaveEvent.entered_family_on": absence_is_fact(_ENTRY),
    "HourlyParentalLeaveEvent.entered_family_on": absence_is_fact(_ENTRY),
    "ParentalLeaveEvent.individual_income": requires_fact(
        "parental_leave", "event.individual_income", FactEnforcement.REPORTED, _INCOME
    ),
    "ParentalLeaveEvent.prolonged": requires_fact(
        "parental_leave", "event.prolonged", FactEnforcement.REPORTED, _PROLONGED
    ),
    "ParentalLeaveEvent.taken_by_father": requires_fact(
        "parental_leave",
        "event.taken_by_father",
        FactEnforcement.REPORTED,
        "the general top-up of the CCNL; where the father has another one, a "
        "parental_parent_unknown notice",
    ),
    "HourlyParentalLeaveEvent.taken_by_father": requires_fact(
        "parental_leave",
        "event.taken_by_father",
        FactEnforcement.REPORTED,
        "the general top-up of the CCNL; where the father has another one, a "
        "parental_parent_unknown notice",
    ),
    "HourlyParentalLeaveEvent.individual_income": requires_fact(
        "parental_leave", "event.individual_income", FactEnforcement.REPORTED, _INCOME
    ),
    "HourlyParentalLeaveEvent.local_hourly_agreement": requires_fact(
        "parental_leave",
        "event.local_hourly_agreement",
        FactEnforcement.REPORTED,
        _AGREEMENT,
    ),
}
