"""Decision for a certified contractual ending distinct from ordinary dismissal."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.termination.notice.band.services import _issue
from italian_payroll_engine.termination.notice.end.validators import checked_end
from italian_payroll_engine.termination.notice.posting.services import decided

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_CERTIFIED_ENDINGS = frozenset({
    TerminationCause.FIXED_TERM_EXPIRY,
    TerminationCause.MANDATORY_RETIREMENT,
    TerminationCause.RECRUITMENT_REVOKED,
    TerminationCause.NEW_APPOINTMENT_PROBATION_WAIVER,
})


def exempt_ending(
    event: NoticeIndemnityEvent, terms: NoticeTerms, ctx: _EventHandlerCtx
) -> EventEffect | None:
    """Apply a sourced no-notice clause to the declared end of employment.

    Returns:
        None for ordinary endings, a coverage issue for an unmapped certified
        ending, or a zero-amount decision citing the exemption.

    Raises:
        InvalidInputError: If the end date or the contract type is incompatible.
    """
    cause = terms.ended_by
    if cause is None or cause not in _CERTIFIED_ENDINGS:
        return None
    rule = None if terms.rules is None else terms.rules.exempt_endings.get(cause)
    if rule is None:
        return _issue(
            "notice_exemption_missing", f"No notice clause covers {cause.value}"
        )
    if cause is TerminationCause.FIXED_TERM_EXPIRY and terms.fixed_term is None:
        msg = "Fixed-term expiry requires a fixed-term employment contract"
        raise InvalidInputError(
            msg, field="Employment.contract_type", feature="termination_notice"
        )
    ended = checked_end(event, terms, ctx, contractual_exemption=True)
    decision = decided(
        terms,
        "notice_not_owed_for_certified_ending",
        Decimal(0),
        {"cause": cause.value, "ended_on": ended.isoformat()},
    )
    return EventEffect(
        decisions=[
            replace(
                decision,
                source=rule.location,
                rule=f"{terms.rule}.exempt_endings.{cause.value}",
            )
        ]
    )
