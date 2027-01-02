"""Defaults of the public sickness-episode event facts."""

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

SICKNESS_DEFAULTS: Mapping[str, FieldDefault] = {
    "SicknessEpisode.inps_recognized": requires_fact(
        "sickness",
        "event.inps_recognized",
        FactEnforcement.REPORTED,
        "unknown recognition: an employer supplement conditional on INPS "
        "recognition is unpaid, with a provisional sickness_recognition_unknown issue",
    ),
    "SicknessEpisode.contractual_daily_wage_by_year": requires_fact(
        "sickness",
        "event.contractual_daily_wage_by_year",
        FactEnforcement.REPORTED,
        "unknown reference-date contractual daily wage: an employer supplement "
        "based on it is unpaid, with a provisional "
        "sickness_reference_wage_unknown issue",
    ),
    "SicknessEpisode.certified_until": absence_is_fact(
        "the certificate ends on the last day of the episode"
    ),
    "SicknessEpisode.same_episode_certified_on": absence_is_fact(
        "no certificate that the days are of one illness: the ordinary comporto"
    ),
    "SicknessEpisode.periodic_check": absence_is_fact("an ordinary sickness absence"),
    "SicknessEpisode.medical_visit_hours": absence_is_fact(
        "an illness or whole-day visit, not an hourly appointment in the history"
    ),
    "SicknessEpisode.missed_check_on": absence_is_fact(
        "no medical check missed without a reason"
    ),
    "SicknessEpisode.checked_until": absence_is_fact(
        "no earlier check: a missed one takes the pay from the first day"
    ),
    "SicknessEpisode.waiting_monthly_global_addition": requires_fact(
        "sickness",
        "event.waiting_monthly_global_addition",
        FactEnforcement.REPORTED,
        "With no stated eligible additions, use the known components of global pay.",
    ),
    "SicknessEpisode.prior_normal_net_monthly_pay": requires_fact(
        "sickness",
        "event.prior_normal_net_monthly_pay",
        FactEnforcement.REPORTED,
        "Use the current normal wage if the historical net comparator is missing.",
    ),
    "SicknessEpisode.wage_guarantee_net": absence_is_fact(
        "no cassa integrazione reduces the hours of the sick days"
    ),
    "SicknessEpisode.in_wage_guarantee": absence_is_fact(
        "no cassa integrazione reduces the hours of the sick days; a CCNL that "
        "then owes a share of its sick pay says so in a notice"
    ),
    "SicknessEpisode.unjustified_absence_hours_before": absence_is_fact(
        "no unjustified absence in the calendar month before the illness"
    ),
    "SicknessEpisode.daily_contributions": requires_fact(
        "sickness",
        "event.daily_contributions",
        FactEnforcement.REPORTED,
        "unknown contributions: an INPS regime with a requirement pays its "
        "share, with a provisional sickness_daily_contributions_unknown issue",
    ),
    "SicknessEpisode.serious_illness": requires_fact(
        "sickness",
        "event.serious_illness",
        FactEnforcement.REPORTED,
        "unknown seriousness: a CCNL with a serious-illness treatment pays "
        "the episode as an ordinary one, with a provisional "
        "sickness_serious_illness_unknown issue",
    ),
    "SicknessEpisode.service_cause": absence_is_fact(
        "no recognized illness due to service; ordinary sickness rates apply"
    ),
    "SicknessEpisode.serious_illness_kind": absence_is_fact(
        "the ordinary comporto and sick-pay limit; extended eligibility requires "
        "a documented qualifying condition (including a current specialist "
        "certificate for a listed grave pathology, certified L. 68/99 civil "
        "disability, or certified life-saving therapy related to either condition)"
    ),
    "SicknessEpisode.intensive_support_disability_illness": requires_fact(
        "sickness",
        "event.intensive_support_disability_illness",
        FactEnforcement.REPORTED,
        "without certification of intensive support and direct attribution, "
        "the ordinary limits apply; qualifying days may need adjustment",
    ),
    "SicknessEpisode.excluded_comporto_days": absence_is_fact("every sick day counts"),
    "SicknessEpisode.convalescence": requires_fact(
        "sickness",
        "event.convalescence",
        FactEnforcement.REPORTED,
        "unknown convalescence after a hospital stay: a CCNL that leaves it "
        "out of the counts counts its days, with a provisional "
        "sickness_convalescence_unknown issue",
    ),
    "SicknessEpisode.continuous_work_days_before": requires_fact(
        "sickness",
        "event.continuous_work_days_before",
        FactEnforcement.REPORTED,
        "the work-streak supplement requires certified days before the episode; "
        "sickness_continuous_work_unknown reports the missing fact",
    ),
    "SicknessEpisode.prior_inps_days_in_year": absence_is_fact(
        "no supplemental aggregate days; count only the dated sickness history"
    ),
    "SicknessEpisode.prior_worked_days": requires_fact(
        "sickness",
        "event.prior_worked_days",
        FactEnforcement.REPORTED,
        "unknown days of work before a fixed-term episode: the D.L. 463/1983 "
        "art. 5 limit is not applied, with a provisional "
        "sickness_fixed_term_prior_work_unknown issue",
    ),
    "SicknessEpisode.agricultural_days": requires_fact(
        "sickness",
        "event.agricultural_days",
        FactEnforcement.REPORTED,
        "unknown days in the elenchi of an operaio agricolo a tempo "
        "determinato: INPS pays up to 180 days a year, with a provisional "
        "sickness_agricultural_days_unknown issue",
    ),
    "SicknessEpisode.short_absence_exempt": requires_fact(
        "sickness",
        "event.short_absence_exempt",
        FactEnforcement.REPORTED,
        "unknown exemption: a short absence the CCNL could pay less has a "
        "missing_fact short_absence_exempt blocker and is paid unreduced",
    ),
    "SicknessEpisode.during_notice": requires_fact(
        "sickness",
        "event.during_notice",
        FactEnforcement.REPORTED,
        "unknown whether the illness started while the notice was worked: the "
        "ordinary sick pay, with a non-blocking sickness_during_notice_unstated "
        "notice when the CCNL pays it apart and the employment ends",
    ),
    "SicknessEpisode.has_dependants": requires_fact(
        "sickness",
        "event.has_dependants",
        FactEnforcement.REPORTED,
        "unknown dependants: the days of a hospital stay have the whole INPS "
        "indemnity, with a sickness_dependants_unknown notice; False pays two "
        "fifths of it until the day before the discharge",
    ),
    "SicknessEpisode.dependants": requires_fact(
        "sickness",
        "event.dependants",
        FactEnforcement.REPORTED,
        "unknown number of dependants: the reduced days have the ordinary rate, "
        "with a non-blocking sickness_dependants_unstated notice when the CCNL "
        "pays more with several",
    ),
}
