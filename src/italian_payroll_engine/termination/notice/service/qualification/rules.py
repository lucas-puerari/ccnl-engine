"""Notice service credited after a change of worker qualification."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.termination.notice.models import NoticeRules
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["former_service_unknown", "former_share", "weighted_service"]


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
        Whether a stated total service lacks the former months the rule needs.
    """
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
