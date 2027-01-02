"""Notice service credited after a change of worker qualification."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.termination.notice.models import NoticeRules
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = [
    "assumed_service_issues",
    "former_service_unknown",
    "former_share",
    "weighted_service",
]


def former_share(rules: NoticeRules, terms: NoticeTerms) -> Decimal | None:
    """Find the band policy for crediting service in the former qualification.

    Returns:
        The first stated role's share in rule order, otherwise the current
        category's share, or ``None`` if the worker has no such policy.
    """
    shares, roles = rules.prior_operaio_shares, terms.roles or frozenset()
    category = "" if terms.category is None else terms.category.value
    return next(
        (share for role, share in shares.items() if role in roles), shares.get(category)
    )


def former_service_unknown(rules: NoticeRules, terms: NoticeTerms) -> bool:
    """Check the prior qualification fact without changing legacy agreements.

    Returns:
        Whether a stated total service lacks the former months the rule needs
        and the rule does not count them as none.
    """
    return not rules.former_service_assumed_none and _former_unstated(rules, terms)


def assumed_service_issues(terms: NoticeTerms) -> list[CalculationIssue]:
    """Return the notice of former service the run counts as none.

    Returns:
        A notice that leaves the payslip payable, when the rule of the CCNL
        allows the reading and the months are not stated; else nothing.
    """
    rules = terms.rules
    if (
        rules is None
        or not rules.former_service_assumed_none
        or not _former_unstated(rules, terms)
    ):
        return []
    return [
        CalculationIssue(
            code="notice_former_service_assumed_none",
            message=(
                "the notice credits part of the former operaio service and none "
                "is stated: the whole service counts as served in the present "
                "category; state SeniorityFact.operaio_months otherwise"
            ),
            status=CalculationStatus.PROVISIONAL,
            fact="seniority",
            capability="termination_notice",
            blocks=False,
        )
    ]


def _former_unstated(rules: NoticeRules, terms: NoticeTerms) -> bool:
    fact = terms.seniority
    return (
        fact is not None
        and fact.operaio_months is None
        and former_share(rules, terms) is not None
    )


def weighted_service(
    months: int, part: bool, former: int, share: Decimal
) -> tuple[int, bool]:
    """Credit the stated fraction of previously served operaio months.

    Returns:
        Whole months and a flag for any remaining fraction, so that a
        cutoff measured to the day is not rounded back into the lower band.
    """
    previous = min(months, former)
    exact = months - previous + previous * share
    whole = int(exact)
    return whole, part or exact > whole
