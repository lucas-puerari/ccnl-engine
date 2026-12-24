"""Whether an unstated regime of the employer could change the notice.

A CCNL may set the notice by the sub-sector of the employer
(``SubsectorRules.notice``).  Some set it whole (Servizi ambientali art. 69:
the companies of the CCNL of 10 July 2016 keep its notice); the craft section
of Logistica (Art. 6 F, p. 110) adds only the notice of a fixed-term worker who
resigns, and every other end has the same notice in a craft firm.  Industria
turistica gives a notice of its own to the seasonal hotels alone (art. 158):
the sub-sector is asked of a seasonal business, not of the others.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.seasonal.rules import seasonal_business
from ccnl_engine.employment.fixed_term.inputs import FixedTerm
from ccnl_engine.employment.period.causes import TerminationCause

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.period.requests import PeriodCalculationRequest
    from ccnl_engine.termination.notice.models import NoticeRules

__all__ = ["regime_unknown"]


def regime_unknown(ccnl: CCNL, request: PeriodCalculationRequest) -> bool:
    """Return whether the notice depends on a sub-sector the employer omits.

    Returns:
        ``True`` when the sub-sector is not stated and one of the CCNL has a
        notice other than the general one for the end of this employment.  A
        fixed term has a notice only when the worker resigns under a clause
        that sets one.
    """
    work = ccnl.work_rules
    if work is None or request.employer.subsector is not None:
        return False
    own = [r.notice for r in work.subsector_rules.values() if r.notice is not None]
    if not isinstance(request.contract_type, FixedTerm):
        seasonal = seasonal_business(ccnl, request.employer.options)
        general = _open_ended(work.notice, seasonal=seasonal)
        return any(_open_ended(rules, seasonal=seasonal) != general for rules in own)
    period = request.employment_period
    if period is None or period.ended_by is not TerminationCause.RESIGNATION:
        return False
    clauses = any(rules.fixed_term_resignation is not None for rules in own)
    return clauses and any(rules != work.notice for rules in own)


def _open_ended(rules: NoticeRules | None, *, seasonal: bool) -> NoticeRules | None:
    """Return ``rules`` with what an open-ended contract of the business reads.

    Returns:
        A copy without the clauses of the fixed terms, nor the bands of a
        seasonal business when it is not one, nor the conventional seniority,
        whose stated months the general rules refuse; ``None`` without rules.
    """
    if rules is None:
        return None
    unread: dict[str, object] = {
        "fixed_term_resignation": None,
        "fixed_term_end": None,
        "conventional_seniority_max_months": None,
    }
    if not seasonal:
        unread["seasonal_bands"] = ()
    return rules.model_copy(update=unread)
