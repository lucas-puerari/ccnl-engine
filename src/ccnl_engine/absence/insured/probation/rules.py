"""The injury of an apprentice in the probation, where the CCNL leaves it out.

Federmeccanica, annex on the professional apprenticeship, art. 10: "per
infortunio e malattia dell'apprendista non in prova, si applica quanto
previsto dagli artt. 1 e 2" of the CCNL.  In the probation the law alone is
due: the day of the injury whole, 60% of the pay of the waiting days and the
INAIL indemnity.  The injury prolongs the probation by its length (art. 7 of
the annex, D.Lgs. 104/2022 art. 7 c. 3), so one that starts in it stays in it
to its end.  The top-up of a holiday has its own clause and stays.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.sickness.issue.probation.rules import within_longest

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.injury_models import InjuryRules
    from ccnl_engine.absence.insured.services import InsuredTerms

__all__ = ["PROBATION_UNKNOWN", "probation_issues", "probation_rules"]

#: The CCNL treats the injury after the probation, whose end is not stated.
PROBATION_UNKNOWN = "injury_probation_unknown"


def probation_rules(
    rules: InjuryRules, terms: InsuredTerms, injury_on: date
) -> InjuryRules:
    """Return ``rules`` without the CCNL pay for an apprentice in the probation.

    Returns:
        ``rules`` unchanged for every other worker, for a CCNL without the
        condition, after the probation and when its end is not stated.
    """
    until = None if terms.period is None else terms.period.probation_until
    if (
        not (rules.apprentice_after_probation and terms.apprentice)
        or until is None
        or injury_on > until
    ):
        return rules
    return rules.model_copy(
        update={
            "carenza_rate": None,
            "integration_rate": None,
            "integration_bands": (),
            "hourly_integration": None,
        }
    )


def probation_issues(
    rules: InjuryRules | None, terms: InsuredTerms, injury_on: date
) -> tuple[CalculationIssue, ...]:
    """Return the issue of a probation not stated that can cover the injury.

    Returns:
        The missing fact for an apprentice injured within the longest
        probation of the law, the CCNL paying after it; nothing otherwise.
    """
    if rules is None or not (rules.apprentice_after_probation and terms.apprentice):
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
            "The CCNL pays the injury of an apprentice after the periodo di prova; "
            "state its end (EmploymentPeriod.probation_until), the treatment is "
            "paid meanwhile.",
            CalculationStatus.PROVISIONAL,
            fact="probation_until",
            capability="workplace_injury",
        ),
    )
