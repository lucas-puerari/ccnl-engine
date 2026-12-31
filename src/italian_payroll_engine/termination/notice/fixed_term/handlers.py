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

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.models import FixedTermIndemnityItem
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)
from italian_payroll_engine.termination.notice.band.services import NOTICE, _issue
from italian_payroll_engine.termination.notice.fixed_term.debt.rules import (
    early_end_debt,
    fault_notice,
    worker_owes,
)
from italian_payroll_engine.termination.notice.fixed_term.rules import (
    months_left,
    owed_share,
)
from italian_payroll_engine.termination.notice.protection.rules import in_probation
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.termination.notice.fixed_term.models import FixedTermEnd
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.services import NoticeTerms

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


def _cause(
    terms: NoticeTerms, rule: FixedTermEnd
) -> tuple[TerminationCause, bool | None] | EventEffect:
    """Return how the contract ends, or the fact it misses.

    Returns:
        The cause and the just cause, or the ``missing_fact`` issue of
        ``ended_by``, or of ``just_cause`` on a dismissal, and on a
        resignation when the CCNL makes the worker owe the pay left.  A
        resignation in the protected period of a parent counts as one for
        just cause (D.Lgs. 151/2001 art. 55 cc. 1 and 5).
    """
    cause = terms.ended_by
    if cause is None:
        return _issue(
            "fixed_term_end_cause_unknown",
            "the pay left to the term of a fixed-term contract depends on how "
            "it ends (EmploymentPeriod.ended_by), which is not stated",
            fact="ended_by",
        )
    resigned = cause is TerminationCause.RESIGNATION and rule.worker_owes is not None
    if resigned and terms.protected_parent:
        return cause, True
    if resigned and terms.just_cause is None:
        return _issue(
            "fixed_term_end_just_cause_unknown",
            "a resignation before the term owes the employer the pay left to it "
            "according to its just cause (EmploymentPeriod.just_cause), which is "
            "not stated",
            fact="just_cause",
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
        issue of an unstated term or cause; the debt of a worker who ends the
        contract, when the CCNL has it; a nil decision when nothing is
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
    stated = _cause(terms, rule)
    if isinstance(stated, EventEffect):
        return stated
    cause, just_cause = stated
    inputs |= {"cause": cause.value, "just_cause": str(just_cause).lower()}
    if terms.ground is not None:
        inputs["dismissal_ground"] = terms.ground.value
    return _settle(event, terms, rule, (cause, just_cause, left), inputs, ctx)


def _settle(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    rule: FixedTermEnd,
    end: tuple[TerminationCause, bool | None, Decimal],
    inputs: _Inputs,
    ctx: _EventHandlerCtx,
) -> EventEffect:
    """Return who owes the pay left to the term, and how much.

    ``end`` is the cause, the just cause and the monthly pays left.

    Returns:
        Nil in a probation or when nobody owes it, with the notice of a
        dismissal that may be for the worker's fault; the debt of the
        worker; the indemnity of the employer.
    """
    cause, just_cause, left = end
    if in_probation(event, terms):
        reason = "fixed_term_end_in_probation"
        return EventEffect(decisions=[_decision(terms, rule, reason, _ZERO, inputs)])
    share = owed_share(
        rule, cause, just_cause, terms.ground, covered=terms.closure_covered
    )
    owes = share is None and worker_owes(rule, cause, just_cause, terms.disciplinary)
    if share is None and not owes:
        reason = "fixed_term_end_not_owed"
        notice = fault_notice(rule, terms)
        return EventEffect(
            decisions=[_decision(terms, rule, reason, _ZERO, inputs)],
            issues=[] if notice is None else [notice],
        )
    share = share or Decimal(1)
    monthly = terms.monthly_with_ratei
    inputs |= {"months_left": left, "monthly_pay": monthly, "share": share}
    amount = money(monthly * left * share)
    if owes:
        return early_end_debt(event, terms, rule, amount, inputs)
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
        tfr_delta=terms.in_tfr(amount) if treatment.tfr else _ZERO,
        apart_inps_delta=inps,
        decisions=[
            _decision(terms, rule, "fixed_term_end_indemnity_due", amount, inputs)
        ],
    )
