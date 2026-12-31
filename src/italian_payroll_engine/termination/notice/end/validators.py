"""The checks of the act that ends an open-ended employment."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["checked_end"]

_FEATURE = "termination_notice"


def checked_end(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    ctx: _EventHandlerCtx,
    *,
    contractual_exemption: bool = False,
) -> date:
    """Return the last day of the employment, the event checked against it.

    Returns:
        The last day of the employment.

    Raises:
        InvalidInputError: When the employment has no end, is not
            open-ended, ends in another month than the run's, or before
            the act.
    """
    ended = terms.ended_on
    if ended is None:
        msg = "NoticeIndemnityEvent needs Employment.employment_period.ended_on"
        raise InvalidInputError(
            msg, field="Employment.employment_period", feature=_FEATURE
        )
    if (
        not contractual_exemption
        and not terms.permanent
        and not terms.regime_unknown
        and not (
            terms.fixed_term is not None
            and terms.rules is not None
            and terms.rules.fixed_term_contract_notice is not None
        )
    ):
        msg = "the notice of art. 2118 c.c. ends an open-ended contract only"
        raise InvalidInputError(msg, field="Employment.contract_type", feature=_FEATURE)
    if (ctx.cp.year, ctx.cp.month) != (ended.year, ended.month):
        msg = (
            "NoticeIndemnityEvent must be passed to the run of the month of "
            f"the last day of the employment, {ended:%B %Y}"
        )
        raise InvalidInputError(msg, field="NoticeIndemnityEvent", feature=_FEATURE)
    if event.received_on > ended:
        msg = "NoticeIndemnityEvent.received_on must not follow the last day"
        raise InvalidInputError(
            msg, field="NoticeIndemnityEvent.received_on", feature=_FEATURE
        )
    return ended
