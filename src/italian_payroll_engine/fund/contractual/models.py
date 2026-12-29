"""Contractual contribution of a run and the issues that leave it out."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.validity.rules import TimeSeries

#: Capability of the contractual contribution.
FEATURE = "pension_fund_contribution"
CATEGORY_UNKNOWN = CalculationIssue(
    code="contractual_fund_category_unknown",
    capability=FEATURE,
    message=(
        "the contractual fund contribution of the CCNL depends on the worker "
        "category, which the level leaves open: the amounts shown leave it "
        "out; state Employment.category"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="category",
)
HOURS_UNKNOWN = CalculationIssue(
    code="contractual_fund_hours_unknown",
    capability=FEATURE,
    message=(
        "the contractual fund contribution of an operaio is an amount per "
        "ordinary hour worked, which the run does not state: the amounts "
        "shown leave it out; state PeriodFacts.ordinary_hours_worked"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="ordinary_hours_worked",
)
#: The hours of the first months of an operaio newly hired are not stated.
EARLIER_HOURS_UNKNOWN = CalculationIssue(
    code="contractual_fund_earlier_hours_unknown",
    capability=FEATURE,
    message=(
        "the contractual fund contribution of the first months of an operaio "
        "newly hired, or the sum paid in its place at the end, is on the "
        "ordinary hours of each earlier month of the employment: the amounts "
        "shown leave it out; state PeriodFacts.earlier_ordinary_hours"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="earlier_ordinary_hours",
)
UNCOVERED = CalculationIssue(
    code="contractual_fund_not_computed",
    capability=FEATURE,
    message=(
        "the CCNL owes its fund a contractual contribution for this worker "
        "that the engine does not compute (e.g. the Prevedi amount per hour "
        "worked of an operaio): the amounts shown leave it out"
    ),
    status=CalculationStatus.INCOMPLETE,
    cause=IssueCause.RULE,
)


@dataclass(frozen=True)
class ContractualRun:
    """Contractual contribution of one run.

    Attributes:
        amount: Amount the run owes.
        series: Amount series of the clause the run read, if any.
        key: Key of ``series`` in the clause (``5``, ``apprentice``,
            ``hourly[2]``...).
        paths: Limitation paths the run traversed.
        issue: Missing fact that leaves the amount out, if any.
        not_enrolled: Series of the amount added for a worker not enrolled
            voluntarily, when the run read it.
    """

    amount: Decimal = Decimal(0)
    series: TimeSeries | None = None
    paths: frozenset[str] = frozenset()
    key: str = ""
    issue: CalculationIssue | None = None
    not_enrolled: TimeSeries | None = None
