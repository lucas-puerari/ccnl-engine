"""The income condition of the parental leave beyond the indemnified months.

Art. 34 c. 3 D.Lgs. 151/2001 pays the further months 30% "a condizione che
il reddito individuale dell'interessato sia inferiore a 2,5 volte l'importo
del trattamento minimo di pensione": the income is a fact of the parent
(``individual_income``) and the minimum a figure of the INPS circular of the
year (``ParentalRates.minimum_pension_yearly``).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.absence.insured.parental.inputs import (
        ParentalLeaveEvent,
    )

__all__ = [
    "INCOME_UNKNOWN",
    "PROLONGATION_UNSTATED",
    "further_days_check",
    "income_check",
]

#: Issue of a further month whose parent's income is not stated.
INCOME_UNKNOWN = "parental_income_unknown"
#: Notice of unpaid further days that could be the prolongation of art. 33.
PROLONGATION_UNSTATED = "parental_prolongation_unstated"


def income_check(
    rates: Mapping[date, Decimal | None],
    days: Iterable[date],
    income: Decimal | None,
    capability: str,
) -> tuple[CalculationIssue | None, bool]:
    """Tell what a day without a rate needs.

    Returns:
        A missing-fact issue when a day of ``days`` has no rate and the
        income is not stated, and whether the rate is missing for the
        year's minimum instead (the limitation of unpublished data).
    """
    if all(rates[day] is not None for day in days):
        return None, False
    if income is not None:
        return None, True
    issue = CalculationIssue(
        code=INCOME_UNKNOWN,
        message=(
            "the parental leave runs past the indemnified months: state the "
            "parent's individual_income of the year (art. 34 c. 3 D.Lgs. "
            "151/2001: 30% below 2.5 times the trattamento minimo), or prolonged "
            "when it is the prolongation of art. 33"
        ),
        status=CalculationStatus.INCOMPLETE,
        capability=capability,
        fact="individual_income",
        cause=IssueCause.FACT,
    )
    return issue, False


def further_days_check(
    event: ParentalLeaveEvent,
    rates: Mapping[date, Decimal | None],
    days: Iterable[date],
    capability: str,
) -> tuple[list[CalculationIssue], bool]:
    """Tell what the days past the indemnified months need.

    Returns:
        The issue of :func:`income_check`, or a notice that does not block
        when a day of ``days`` is paid nothing and the event does not say
        whether it is the prolongation for a child with a serious
        disability (art. 34 c. 2 D.Lgs. 151/2001: 30% at any income); and
        whether the year's minimum is missing.
    """
    days = tuple(days)
    issue, unpublished = income_check(rates, days, event.individual_income, capability)
    if issue is not None:
        return [issue], unpublished
    if event.prolonged is not None or all(rates[day] for day in days):
        return [], unpublished
    notice = CalculationIssue(
        code=PROLONGATION_UNSTATED,
        message=(
            "the parental leave runs past the indemnified months and its days "
            "are paid nothing; INPS pays them 30% at any income when they are "
            "the prolongation for a child with a serious disability (artt. 33 "
            "and 34 c. 2 D.Lgs. 151/2001): state ParentalLeaveEvent.prolonged"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability=capability,
        fact="prolonged",
        blocks=False,
    )
    return [notice], unpublished
