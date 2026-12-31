"""Defaults of the fact types of :mod:`italian_payroll_engine.inputs`."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.fact.fixed_term.policies import FIXED_TERM_DEFAULTS
from italian_payroll_engine.default.fact.pension_fund.policies import (
    PENSION_FUND_DEFAULTS,
)
from italian_payroll_engine.default.fact.state.policies import STATE_DEFAULTS
from italian_payroll_engine.default.models import (
    FactEnforcement,
    absence_is_fact,
    requires_fact,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["FACT_DEFAULTS"]

_REPORTED = FactEnforcement.REPORTED


def _dependent(fact: str, reason: str) -> FieldDefault:
    return requires_fact("family_deductions", fact, _REPORTED, reason)


def _advances(field: str, fact: str) -> FieldDefault:
    reason = f"unknown {field} of the fund: the separate tax of a TFR the engine "
    reason += f"computes (art. 19 c. 4 TUIR) has a missing_fact {fact} blocker"
    return requires_fact(
        "termination_tfr", f"employment.tfr_fund.{field}", _REPORTED, reason
    )


#: Accounts of imported balances: zero is an account without movement.
_ACCOUNTS = (
    "gross",
    "taxable",
    "inps_employee",
    "pension_deducted",
    "renewal_taxed",
    "nurse_overtime_taxed",
    "irpef_withheld",
    "surtax_withheld",
    "municipal_advance_withheld",
    "regional_settled",
    "municipal_settled",
    "fringe_value",
    "fringe_taxed",
    "pdr",
    "trattamento_recognized",
    "trattamento_recovered",
    "somma_esente_recognized",
    "somma_esente_recovered",
    "ulteriore_recognized",
    "ulteriore_recovered",
    "irpef_shortfall",
    "surtax_shortfall",
    "credit_recovery_shortfall",
    "work_time_regime_used",
)
#: Annual amounts last computed by the previous provider, and their reasons.
_LAST_COMPUTED = tuple(
    f"{credit}_{suffix}"
    for credit in ("trattamento", "somma_esente", "ulteriore")
    for suffix in ("due", "reason")
)
_ACCOUNT = absence_is_fact(
    "an imported account left out had no movement: the previous provider "
    "states every account it kept"
)
_NOT_COMPUTED = absence_is_fact(
    "the previous provider did not compute the annual amount: the engine "
    "computes it from the imported totals"
)
_IMPORTED_LIST = absence_is_fact(
    "nothing of that kind happened earlier in the tax year"
)


#: Classification of each defaulted field of the fact types.
FACT_DEFAULTS: Mapping[str, FieldDefault] = {
    **FIXED_TERM_DEFAULTS,
    **STATE_DEFAULTS,
    **PENSION_FUND_DEFAULTS,
    "EmploymentSpell.unpaid_days": absence_is_fact(
        "every day of the spell was paid; the days without any pay are listed"
    ),
    "ContributionHistory.contributory_option": absence_is_fact(
        "the option for the contributory system is an act of the worker "
        "(L. 335/1995 art. 1 c. 23): not exercised unless stated"
    ),
    "Dependent.birth_date": requires_fact(
        "family_deductions",
        "dependent.birth_date",
        _REPORTED,
        "a child without it raises an input error; no other dependant reads it",
    ),
    "Dependent.disabled": absence_is_fact(
        "the increased deduction needs a certified disability (L. 104/1992 "
        "art. 3): not stated, it does not apply"
    ),
    "Dependent.own_income": _dependent(
        "own_income",
        "unknown own income (art. 12 c. 2 TUIR): a dependant that may qualify "
        "takes no deduction and the run has a missing_fact own_income "
        "blocker; it also leaves the fringe-benefit threshold of a child open",
    ),
    "Dependent.allocation_pct": _dependent(
        "allocation_pct",
        "unknown share of a child or an ascendant (art. 12 c. 1 lett. c and "
        "d TUIR): no deduction and a missing_fact allocation_pct blocker; a "
        "spouse takes the whole deduction",
    ),
    "Dependent.cohabiting": _dependent(
        "cohabiting",
        "unknown cohabitation of an ascendant (art. 12 c. 1 lett. d TUIR): no "
        "deduction and a missing_fact cohabiting blocker",
    ),
    "Dependent.residency_eligibility": _dependent(
        "residency_eligibility",
        "unknown condition of art. 12 c. 2-bis TUIR: a dependant that may "
        "qualify takes no deduction and the run has a missing_fact "
        "residency_eligibility blocker",
    ),
    "EmploymentPeriod.ended_on": absence_is_fact("the employment has not ended"),
    "WorkPattern.weekday_hours": absence_is_fact(
        "the week is not split by day: weekly_hours alone sets the part-time "
        "ratio of a month worked"
    ),
    "WorkPattern.months": absence_is_fact("every month of the year is worked"),
    "FamilyComposition.dependents": absence_is_fact(
        "a composition without dependants states that there is none"
    ),
    "FamilyComposition.taxpayer_disabled": absence_is_fact("no disability declared"),
    "FamilyComposition.sole_parent": absence_is_fact(
        "the sole-parent condition of art. 12 c. 1 lett. c TUIR is declared "
        "by the worker: not declared, it does not apply"
    ),
    "InpsBaseYtd.own": absence_is_fact(
        "no base of this employment in the competence year"
    ),
    "InpsBaseYtd.other_employers": requires_fact(
        "inps_employee",
        "other_employers",
        _REPORTED,
        "unknown base of other employments: a run whose INPS rules carry a "
        "massimale the worker may be subject to or a 1% threshold has a "
        "missing_fact other_employers blocker; 0 states none",
    ),
    "InpsBaseYtd.additional_ivs": absence_is_fact(
        "this employment withheld no additional 1% IVS in the competence year"
    ),
    "InpsBaseYtd.other_employers_additional_ivs": requires_fact(
        "inps_employee",
        "opening_balances.inps_bases.other_employers_additional_ivs",
        _REPORTED,
        "unknown 1% of the other employers: with a base of theirs, a run "
        "settling the additional 1% IVS has a missing_fact blocker",
    ),
    "InpsBaseYtd.month": absence_is_fact(
        "the next run is the first of this employment in its competence month"
    ),
    "InpsBaseYtd.month_base": absence_is_fact(
        "the next run is the first of this employment in its competence month"
    ),
    "OpeningBalances.payments": _IMPORTED_LIST,
    "OpeningBalances.competence_runs": _IMPORTED_LIST,
    "OpeningBalances.sickness_episodes": _IMPORTED_LIST,
    "OpeningBalances.entry_absence_days": absence_is_fact(
        "no day of the employment before the import was out of effective "
        "service, besides the imported sickness episodes"
    ),
    "OpeningBalances.entry_absence_hours": absence_is_fact(
        "no absence of hours before the import was out of effective service"
    ),
    "OpeningBalances.sickness_known_from": requires_fact(
        "sickness",
        "opening_balances.sickness_known_from",
        _REPORTED,
        "the imported episodes list the sickness of the tax year only: a CCNL "
        "that counts earlier years has a missing_fact sickness_known_from "
        "blocker when the days before 1 January could change a sick day",
    ),
    **{f"OpeningBalances.{name}": _ACCOUNT for name in _ACCOUNTS},
    **{f"OpeningBalances.{name}": _NOT_COMPUTED for name in _LAST_COMPUTED},
    "OpeningBalances.tfr_quotas": requires_fact(
        "termination_tfr",
        "opening_balances.tfr_quotas",
        _REPORTED,
        "unknown TFR accrued by the imported runs: a termination whose TFR the "
        "engine computes has a missing_fact tfr_quotas blocker",
    ),
    **{
        f"TfrAdvancePaid.{name}": requires_fact(
            "termination_tfr",
            f"opening_balances.tfr_quotas.advances.{name}",
            _REPORTED,
            f"unknown {name} of an advance of the year: the separate tax of a "
            "later advance or of the TFR the engine computes (art. 19 c. 4 TUIR) "
            "has a missing_fact advances blocker",
        )
        for name in ("taxable", "tax")
    },
    "TfrQuotaYtd.advances": absence_is_fact(
        "no advance on the TFR was paid in the year"
    ),
    "TfrQuotaYtd.amount": absence_is_fact(
        "no TFR accrued with the employer in the competence year"
    ),
    "TfrFundBalance.revaluations": requires_fact(
        "termination_tfr",
        "employment.tfr_fund.revaluations",
        _REPORTED,
        "unknown revaluations in the fund: the separate tax of a TFR the "
        "engine computes (art. 19 c. 1 TUIR) has a missing_fact revaluations "
        "blocker",
    ),
    "TfrFundBalance.advances": _advances("advances", "advances"),
    "TfrFundBalance.advances_taxable": _advances(
        "advances_taxable", "advances_taxable"
    ),
    "TfrFundBalance.advances_tax": _advances("advances_tax", "advances_taxable"),
    "OpeningBalances.employment_spells": absence_is_fact(
        "the totals hold no earlier employment of the tax year: the next run "
        "adds the days of its own"
    ),
    "OpeningBalances.insurer_ferie": requires_fact(
        "workplace_injury",
        "opening_balances.insurer_ferie",
        FactEnforcement.REPORTED,
        "unknown part of the INAIL indemnities for ferie still to take: a CCNL "
        "that withholds it withholds nothing, with the notice "
        "insurer_ferie_unknown",
    ),
    "OpeningBalances.leave_balances": requires_fact(
        "termination_residual_leave",
        "opening_balances.leave_balances",
        _REPORTED,
        "the leave of the previous provider is not known: the run that closes "
        "the employment pays no residual leave and has a missing_fact "
        "leave_balances blocker",
    ),
    "OpeningBalances.net_pay_debt": absence_is_fact(
        "the previous provider left no debt of the worker to recover"
    ),
    "OpeningBalances.extra_month_windows": absence_is_fact(
        "the windows of the previous provider are not known: they are known "
        "from the month after the import, an older one with a notice"
    ),
    "LeaveBalance.accrual_month": absence_is_fact(
        "the hours of the bank have no month stated: they keep the December "
        "deadline of their year",
    ),
    "LeaveBalance.fraction_days": absence_is_fact(
        "no fraction of month summed: whole months, or a rule that does not "
        "cumulate them"
    ),
    "LeaveBalance.hours_twelfths": absence_is_fact(
        "the hours the days matured at are not kept: the days left are worth "
        "the pay in force"
    ),
    "LeaveBalance.hours_lots": absence_is_fact(
        "the working time of each part of the ferie is not known: the days are "
        "worth the pay in force"
    ),
    "LeaveBalance.hours_changed": absence_is_fact(
        "no change of working time stated for the days of the balance"
    ),
    "LeaveBalance.premium_twelfths": absence_is_fact(
        "the hours of the bank carry no premium of their kind; a bank that pays "
        "one (ASSIV art. 82) rejects unspent hours without it"
    ),
    "LeaveBalance.premium_lots": absence_is_fact(
        "the order the hours were banked in is not kept: hours taken carry the "
        "average premium of the balance"
    ),
    "LeaveBalance.settled": absence_is_fact(
        "the residual of the balance was not paid: a settled balance is the "
        "one paid at the end of the employment"
    ),
    "LeaveBalance.exact": absence_is_fact(
        "the balance was accrued from known facts and sourced rules; the "
        "previous provider states an estimate"
    ),
    "OpeningBalances.deferred_shortfall": absence_is_fact(
        "no written request to defer the shortfall (art. 23 c. 3 DPR 600/1973; "
        "art. 33 c. 4 D.Lgs. 33/2025 from 2027)"
    ),
    "PriorYearTaxFacts.employment_income": requires_fact(
        "rinnovo_substitute_tax",
        "prior_year.employment_income",
        _REPORTED,
        "unknown prior-year income: a regime capped on it is undetermined, "
        "with a blocker, also for the renewal increments a 2026 minimo may "
        "carry",
    ),
    "PriorYearTaxFacts.waived_regimes": absence_is_fact(
        "the worker waived no substitute tax regime in writing"
    ),
    "PriorYearTaxFacts.shortfall_deferral": absence_is_fact(
        "no written request to defer the shortfall"
    ),
    "PriorYearTaxFacts.foreign_taxes": absence_is_fact(
        "no foreign tax paid is declared for the art. 165 TUIR credit"
    ),
    "WorkCalendar.extra_months": absence_is_fact(
        "the calendar the caller builds has no extra month"
    ),
}
