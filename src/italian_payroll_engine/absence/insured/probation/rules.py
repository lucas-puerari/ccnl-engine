"""The injury of a worker in the probation, where the CCNL leaves it out.

Federmeccanica, annex on the professional apprenticeship, art. 10: "per
infortunio e malattia dell'apprendista non in prova, si applica quanto
previsto dagli artt. 1 e 2" of the CCNL.  Autoscuole art. 23 D c. 1 keeps the
treatment for the "lavoratori non in prova" whatever their contract.  In both
the clause of the advance of the INAIL indemnity is part of that treatment
(Federmeccanica art. 1, pp. 156-157).  In the probation the law alone is due:
the day of the injury whole, 60% of the pay of the waiting days and the INAIL
indemnity, which INAIL pays to the worker itself, so that no part of it is
withheld with the extra months or the ferie (Autoscuole art. 23 D c. 5). The
injury prolongs the probation by its length (art. 7 of the annex, D.Lgs.
104/2022 art. 7 c. 3), so one that starts in it stays in it to its end. The
top-up of a holiday has its own clause and stays.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.sickness.issue.probation.rules import within_longest

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.absence.insured.injury.models import InjuryRules
    from italian_payroll_engine.absence.insured.services import InsuredTerms

__all__ = [
    "PAID_BY_INAIL",
    "PROBATION_UNKNOWN",
    "fixed_term_left_out",
    "insurer_issues",
    "law_alone",
    "probation_issues",
    "probation_rules",
]

#: The CCNL treats the injury after the probation, whose end is not stated.
PROBATION_UNKNOWN = "injury_probation_unknown"
#: INAIL pays its indemnity to a worker the advance of the CCNL leaves out.
PAID_BY_INAIL = "injury_indemnity_paid_by_inail"


def _reached(rules: InjuryRules, terms: InsuredTerms) -> bool:
    scope = rules.after_probation
    return scope == "everyone" or (scope == "apprentices" and terms.apprentice)


def fixed_term_left_out(rules: InjuryRules, terms: InsuredTerms) -> bool:
    """Whether the CCNL keeps its pay from this worker, employed for a term.

    Returns:
        True for a fixed-term worker of a clause for the permanent ones; an
        apprentice is one of them (D.Lgs. 81/2015 art. 41 c. 1).
    """
    return rules.not_fixed_term and not (terms.permanent or terms.apprentice)


def law_alone(rules: InjuryRules) -> InjuryRules:
    """Return ``rules`` without the pay the CCNL adds to the law.

    Returns:
        A copy with no top-up and no advance; the holiday keeps its clause.
    """
    return rules.model_copy(
        update={
            "carenza_rate": None,
            "integration_rate": None,
            "integration_bands": (),
            "direct_fund_offset": None,
            "hourly_integration": None,
            "advanced": False,
            "extra_months_withheld": False,
        }
    )


def probation_rules(
    rules: InjuryRules, terms: InsuredTerms, injury_on: date
) -> InjuryRules:
    """Return ``rules`` without the CCNL pay for a worker in the probation.

    Returns:
        ``rules`` unchanged for a worker the condition does not reach, after
        the probation and when its end is not stated.
    """
    until = None if terms.period is None else terms.period.probation_until
    if not _reached(rules, terms) or until is None or injury_on > until:
        return rules
    return law_alone(rules)


def probation_issues(
    rules: InjuryRules | None, terms: InsuredTerms, injury_on: date
) -> tuple[CalculationIssue, ...]:
    """Return the issue of a probation not stated that can cover the injury.

    Returns:
        The missing fact for a worker injured within the longest
        probation of the law, the CCNL paying after it; nothing otherwise.
    """
    if rules is None or not _reached(rules, terms) or fixed_term_left_out(rules, terms):
        return ()
    period = terms.period
    if period is not None and (
        period.probation_until is not None
        or not within_longest(period.started_on, injury_on)
    ):
        return ()
    return (
        CalculationIssue(
            PROBATION_UNKNOWN,
            "The CCNL pays its treatment of a work injury after the periodo di "
            "prova; state its end (EmploymentPeriod.probation_until), the treatment is "
            "paid meanwhile.",
            CalculationStatus.PROVISIONAL,
            fact="probation_until",
            capability="workplace_injury",
        ),
    )


def insurer_issues(
    clause: InjuryRules | None, rules: InjuryRules | None, indemnity: Decimal
) -> tuple[CalculationIssue, ...]:
    """Return the notice of an INAIL indemnity the payslip does not hold.

    Args:
        clause: The injury clause of the CCNL.
        rules: The part of it that reaches the worker.
        indemnity: The INAIL indemnity of the days of the run.

    Returns:
        A notice that does not block, with the amount INAIL pays, when the
        employer advances it to the other workers and not to this one.
    """
    if clause is None or rules is None or not indemnity:
        return ()
    if rules.advanced or not clause.advanced:
        return ()
    return (
        CalculationIssue(
            PAID_BY_INAIL,
            f"INAIL owes the worker {indemnity} for the days of this run and pays "
            "it itself: the CCNL treatment, the advance of the employer included, "
            "does not reach a worker in the probation or hired for a term that it "
            "leaves out, so the payslip does not hold it",
            CalculationStatus.FINAL,
            cause=IssueCause.CONDITION,
            capability="workplace_injury",
            blocks=False,
        ),
    )
