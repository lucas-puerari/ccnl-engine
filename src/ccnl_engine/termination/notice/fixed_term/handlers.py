"""Handler of a fixed-term contract ended before its term.

The act that ends the contract (``NoticeIndemnityEvent``) pays the share of
the pay left to the term the CCNL owes (:mod:`.rules`): the monthly pay of
the notice indemnity (base, seniority and cash allowances of art. 2121 c.c.,
with the rateo of the extra months) times the months and days left.  An
employer that gives the worker another like occupation for the same time
and pay (Pubblici esercizi arts. 96-97: "a meno che [...] non provveda ad
altra analoga occupazione") owes nothing and states no event.

The indemnity is paid on the end of the employment: it is taxed apart like
the notice indemnity (art. 17 c. 1 lett. a TUIR: "altre indennità e somme
percepite una volta tanto in dipendenza della cessazione dei predetti
rapporti").  It pays for work not done, so it is out of the TFR base, like
the notice indemnity (Cass. 19 January 2023 n. 1581).

Whether it is in the INPS base is open; the engine keeps it in.  Art. 12 c. 4
lett. b) L. 153/1969 (as replaced by D.Lgs. 314/1997) leaves out the sums "la
cui erogazione trae origine dalla predetta cessazione", the notice indemnity
alone excepted, and INPS circ. 263/1997, letter B, lists among the sums left
out "le somme erogate per cessazione del rapporto di lavoro a termine prima
della scadenza di questo", but speaks of sums meant to ease the leaving,
which this one is not.  Letter C keeps in what is paid to the worker "per
indennizzarlo della mancata percezione di reddito da lavoro dipendente", with
contributions "nel perdurare del rapporto di lavoro", which here has ended.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationDecision, CalculationStatus
from ccnl_engine.employment.period.causes import TerminationCause
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.event.handlers import EventEffect
from ccnl_engine.ledger.models import AccountKind, PostingIntent
from ccnl_engine.pay_item.models import FixedTermIndemnityItem
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)
from ccnl_engine.termination.notice.fixed_term.rules import months_left, owed_share
from ccnl_engine.termination.notice.protection.rules import in_probation
from ccnl_engine.termination.notice.selection import NOTICE, _issue
from ccnl_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.event.handlers import _EventHandlerCtx
    from ccnl_engine.termination.notice.fixed_term.models import FixedTermEnd
    from ccnl_engine.termination.notice.inputs import NoticeIndemnityEvent
    from ccnl_engine.termination.notice.services import NoticeTerms

__all__ = ["KIND", "handle_fixed_term_end"]

#: Pay item of the indemnity.
KIND = "fixed_term_indemnity_item"
_FEATURE = "termination_notice"
_ZERO = Decimal(0)
type _Inputs = dict[str, Decimal | str]


def _ended(
    event: NoticeIndemnityEvent, terms: NoticeTerms, ctx: _EventHandlerCtx
) -> date:
    """Return the last day of the employment, the event checked against it.

    Returns:
        The last day of the employment.

    Raises:
        InvalidInputError: When the employment has no end, ends in another
            month than the run's, or before the act.
    """
    ended = terms.ended_on
    if ended is None:
        msg = "NoticeIndemnityEvent needs Employment.employment_period.ended_on"
        raise InvalidInputError(
            msg, field="Employment.employment_period", feature=_FEATURE
        )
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


def _decision(
    terms: NoticeTerms,
    rule: FixedTermEnd,
    reason: str,
    amount: Decimal,
    inputs: _Inputs,
) -> CalculationDecision:
    return CalculationDecision(
        capability=NOTICE,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule=f"{terms.rule}.fixed_term_end",
        rule_version=terms.rule_version,
        inputs=inputs,
        source=rule.provenance.location,
        amount=amount,
    )


def _cause(terms: NoticeTerms) -> tuple[TerminationCause, bool | None] | EventEffect:
    """Return how the contract ends, or the fact it misses.

    Returns:
        The cause and the just cause, or the ``missing_fact`` issue of
        ``ended_by``, or of ``just_cause`` on a dismissal.
    """
    cause = terms.ended_by
    if cause is None:
        return _issue(
            "fixed_term_end_cause_unknown",
            "the pay left to the term of a fixed-term contract depends on how "
            "it ends (EmploymentPeriod.ended_by), which is not stated",
            fact="ended_by",
        )
    if cause is TerminationCause.DISMISSAL and terms.just_cause is None:
        return _issue(
            "fixed_term_end_just_cause_unknown",
            "a dismissal before the term owes the pay left to it according to "
            "its just cause (EmploymentPeriod.just_cause), which is not stated",
            fact="just_cause",
        )
    return cause, terms.just_cause


def handle_fixed_term_end(
    event: NoticeIndemnityEvent, terms: NoticeTerms, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the share of the pay left to the term the CCNL owes.

    Returns:
        The item, entry, base deltas and decision; the ``missing_fact``
        issue of an unstated term or cause; a nil decision when nothing is
        owed.
    """
    rule = present(present(terms.rules).fixed_term_end)  # checked by the caller
    contract = present(terms.fixed_term)  # checked by the caller
    ended = _ended(event, terms, ctx)
    term = contract.term_ends_on
    if term is None:
        return _issue(
            "fixed_term_end_term_unknown",
            "the pay left to the term of a fixed-term contract ended early "
            "runs to the agreed term (FixedTerm.term_ends_on), which is not "
            "stated",
            fact="term_ends_on",
        )
    inputs: _Inputs = {
        "received_on": event.received_on.isoformat(),
        "ended_on": ended.isoformat(),
        "term_ends_on": term.isoformat(),
    }
    left = months_left(ended, term)
    if not left:
        return EventEffect(
            decisions=[
                _decision(terms, rule, "fixed_term_ended_at_term", _ZERO, inputs)
            ]
        )
    stated = _cause(terms)
    if isinstance(stated, EventEffect):
        return stated
    cause, just_cause = stated
    inputs |= {"cause": cause.value, "just_cause": str(just_cause).lower()}
    if terms.ground is not None:
        inputs["dismissal_ground"] = terms.ground.value
    if in_probation(event, terms):
        reason = "fixed_term_end_in_probation"
        return EventEffect(decisions=[_decision(terms, rule, reason, _ZERO, inputs)])
    share = owed_share(
        rule, cause, just_cause, terms.ground, covered=terms.closure_covered
    )
    if share is None:
        reason = "fixed_term_end_not_owed"
        return EventEffect(decisions=[_decision(terms, rule, reason, _ZERO, inputs)])
    monthly = terms.monthly_with_ratei
    inputs |= {"months_left": left, "monthly_pay": monthly, "share": share}
    amount = money(monthly * left * share)
    return _post(amount, terms, rule, inputs, ctx)


def _post(
    amount: Decimal,
    terms: NoticeTerms,
    rule: FixedTermEnd,
    inputs: _Inputs,
    ctx: _EventHandlerCtx,
) -> EventEffect:
    resolution = _require_resolution(ctx.resolver, KIND, ctx.context)
    treatment = _treatment_from_resolution(resolution)
    item = FixedTermIndemnityItem(
        item_id=ctx.evt_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(1),
        amount=amount,
    )
    intent = PostingIntent(
        entry_id=f"fixed_term_end_{ctx.evt_id}",
        source_item_id=ctx.evt_id,
        pay_item_kind=KIND,
        account=AccountKind.CASH_EARNINGS,
        amount=amount,
        policy_decision_id=resolution.policy_id,
    )
    inps = amount if treatment.inps else _ZERO
    return EventEffect(
        items=[item],
        intents=[intent],
        inps_delta=inps,
        tfr_delta=amount if treatment.tfr else _ZERO,
        apart_inps_delta=inps,
        decisions=[
            _decision(terms, rule, "fixed_term_end_indemnity_due", amount, inputs)
        ],
    )
