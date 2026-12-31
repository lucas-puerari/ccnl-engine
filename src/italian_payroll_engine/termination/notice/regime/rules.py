"""Whether an unstated regime of the employer could change the notice.

A CCNL may set the notice by the sub-sector of the employer
(``SubsectorRules.notice``).  Some set it whole (Servizi ambientali art. 69:
the companies of the CCNL of 10 July 2016 keep its notice); the craft section
of Logistica (Art. 6 F, p. 110) adds only the notice of a fixed-term worker who
resigns, and every other end has the same notice in a craft firm.  Industria
turistica gives a notice of its own to the seasonal hotels alone (art. 158):
the sub-sector is asked of a seasonal business, not of the others.  Area
comunicazione lengthens the notice of the impiegati of the ICT firms alone (art.
70 bis): an operaio is not asked.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.seasonal.rules import seasonal_business
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.period.causes.types import TerminationCause

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.termination.notice.models import NoticeRules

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
        general = _open_ended(work.notice, request, seasonal=seasonal)
        return any(
            _open_ended(rules, request, seasonal=seasonal) != general for rules in own
        )
    period = request.employment_period
    if period is None or period.ended_by is not TerminationCause.RESIGNATION:
        return False
    clauses = any(rules.fixed_term_resignation is not None for rules in own)
    return clauses and any(rules != work.notice for rules in own)


def _open_ended(
    rules: NoticeRules | None, request: PeriodCalculationRequest, *, seasonal: bool
) -> NoticeRules | None:
    """Return ``rules`` with what the open-ended contract of the worker reads.

    Returns:
        A copy without the bands of other levels and categories, the clauses
        of the fixed terms, the bands of a seasonal business when it is not
        one, the conventional seniority, whose stated months the general rules
        refuse, and the source; ``None`` without rules.
    """
    if rules is None:
        return None
    level, category = request.level_code, request.category
    unread: dict[str, object] = {
        "bands": tuple(
            band
            for band in rules.bands
            if level in band.levels
            and (category is None or category in (band.categories or {category}))
        ),
        "provenance": None,
        "fixed_term_resignation": None,
        "fixed_term_end": None,
        "conventional_seniority_max_months": None,
    }
    if not seasonal:
        unread["seasonal_bands"] = ()
    return rules.model_copy(update=unread)
