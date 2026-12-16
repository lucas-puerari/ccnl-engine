"""Handler of the notice not given: the indemnity the employer owes.

The indemnity is the pay of the notice not worked (art. 2118 c. 2 c.c.):
the monthly pays of the CCNL band (or its calendar days) on the monthly
pay of art. 2121 c.c., with the rateo of the extra months ('ogni altro
compenso di carattere continuativo', which no CCNL can narrow); a
notice partly worked pays the share of its days left.  The item is in the
INPS base (art. 12 c. 4 lett. b L. 153/1969: "fatta salva l'imponibilità
dell'indennità sostitutiva del preavviso"), out of the TFR base unless the
CCNL puts it in (Cass. 19 January 2023 n. 1581: "L'indennità di mancato
preavviso non rientra nella base di computo del T.f.r."), and taxed apart
(art. 17 c. 1 lett. a TUIR) at the rate of the TFR settlement of the run
(art. 19 c. 2).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.event.handlers import EventEffect
from ccnl_engine.ledger.models import AccountKind, PostingIntent
from ccnl_engine.pay_item.models import NoticeIndemnityItem
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)
from ccnl_engine.termination.notice.deferral.rules import deferred
from ccnl_engine.termination.notice.inputs import employer_owes
from ccnl_engine.termination.notice.selection import NOTICE, _band, _issue, _unstated
from ccnl_engine.termination.notice.workdays import band_months, period_of
from ccnl_engine.termination.notice.worker import in_probation, resignation_period
from ccnl_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.event.handlers import _EventHandlerCtx
    from ccnl_engine.termination.notice.inputs import NoticeIndemnityEvent
    from ccnl_engine.termination.notice.models import NoticeBand
    from ccnl_engine.termination.notice.services import NoticeTerms

__all__ = ["NOTICE", "_handle_notice_indemnity"]

_KIND = "notice_indemnity_item"
_FEATURE = "termination_notice"
_ZERO = Decimal(0)
_WITH_JUST_CAUSE = frozenset({TerminationCause.DISMISSAL, TerminationCause.RESIGNATION})
_MONTHS = Decimal(12)
type _Inputs = dict[str, Decimal | str]


def _check(
    event: NoticeIndemnityEvent, terms: NoticeTerms, ctx: _EventHandlerCtx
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
    if not terms.permanent:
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


def _decision(
    terms: NoticeTerms, reason: str, amount: Decimal, inputs: _Inputs
) -> CalculationDecision:
    return CalculationDecision(
        capability=NOTICE,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule=terms.rule,
        rule_version=terms.rule_version,
        inputs=inputs,
        source=terms.source,
        amount=amount,
    )


def _cause(terms: NoticeTerms) -> tuple[TerminationCause, bool | None] | EventEffect:
    """Return how the employment ends, or the fact it misses.

    Returns:
        The cause and the just cause, or the ``missing_fact`` issue of
        ``ended_by``, or of ``just_cause`` on a dismissal or a resignation.
    """
    cause = terms.ended_by
    if cause is None:
        return _issue(
            "notice_cause_unknown",
            "who owes the notice depends on how the employment ends "
            "(EmploymentPeriod.ended_by), which is not stated",
            fact="ended_by",
        )
    if cause in _WITH_JUST_CAUSE and terms.just_cause is None:
        return _issue(
            "notice_just_cause_unknown",
            f"a {cause.value} owes the notice according to its just cause "
            "(EmploymentPeriod.just_cause), which is not stated",
            fact="just_cause",
        )
    return cause, terms.just_cause


def _not_owed(
    cause: TerminationCause, terms: NoticeTerms, inputs: _Inputs, unworked: int | None
) -> EventEffect:
    """Return the effect of a termination whose notice the employer does not owe.

    Returns:
        A resignation without just cause: the issue of the indemnity the
        worker owes for the unworked days, or of the band the CCNL does not
        give for the level; worked in full, or another cause, a nil decision.
    """
    if cause is TerminationCause.RESIGNATION and unworked is None:
        return _issue(
            "notice_band_missing",
            f"the CCNL notice has no resignation band for level {terms.level}: "
            "whether the worker owes an indemnity is not computed",
        )
    if cause is TerminationCause.RESIGNATION and unworked:
        return _issue(
            "notice_owed_by_worker",
            "a resignation without just cause and notice: the worker owes the "
            f"indemnity for {unworked} unworked days (art. 2118 c.c.), which the "
            "engine does not compute",
        )
    reason = "notice_worked" if unworked == 0 else "notice_not_owed"
    return EventEffect(decisions=[_decision(terms, reason, _ZERO, inputs)])


def _resignation(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    inputs: _Inputs,
    ended: date,
    cause: TerminationCause,
) -> EventEffect:
    """Return the effect of a termination the employer owes no notice for.

    A resignation first needs the facts its band depends on: a CCNL notice,
    the service and the role when a resignation band of the level is for
    roles.

    Returns:
        The effect of :func:`_not_owed`, with the week issue when the band
        counts working days on an unstated week.
    """
    if cause is TerminationCause.RESIGNATION:
        missing = _unstated(terms, cause)
        if missing is not None:
            return missing
    period = resignation_period(event, terms)
    effect = _not_owed(
        cause, terms, inputs, None if period is None else period.unworked_days(ended)
    )
    if period is not None:
        effect.issues = [*effect.issues, *_week_issues(period.band, terms)]
    return effect


def _handle_notice_indemnity(
    event: NoticeIndemnityEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the indemnity of the notice not given, when the employer owes it.

    Returns:
        The item, entry, base deltas, decision, issues and limitations.
    """
    terms = present(ctx.notice)  # built by the run
    ended = _check(event, terms, ctx)
    stated = _cause(terms)
    if isinstance(stated, EventEffect):
        return stated
    cause, just_cause = stated
    inputs: _Inputs = {
        "cause": cause.value,
        "just_cause": str(just_cause).lower(),
        "received_on": event.received_on.isoformat(),
        "ended_on": ended.isoformat(),
    }
    if in_probation(event, terms):
        return EventEffect(
            decisions=[_decision(terms, "notice_not_owed_in_probation", _ZERO, inputs)]
        )
    if not employer_owes(cause, just_cause):
        return _resignation(event, terms, inputs, ended, cause)
    found = _band(event, terms)
    if isinstance(found, EventEffect):
        return found
    band, months = found
    rules = present(terms.rules)  # a band comes from the CCNL notice
    starts = rules.start_of(band, event.received_on)
    period = deferred(
        lambda day: period_of(
            band, day, starts, terms.week_days, terms.holidays, terms.absences
        ),
        event.received_on,
        terms.deferral if cause is TerminationCause.DISMISSAL else (),
    )
    unworked = period.unworked_days(ended)
    pays = band_months(band, terms.week_days)
    monthly = terms.monthly * terms.yearly_payments / _MONTHS
    inputs |= {
        "months_of_service": str(months),
        "notice_first_day": period.first_day.isoformat(),
        "notice_last_day": period.last_day.isoformat(),
        "notice_days": str(period.days),
        "unworked_days": str(unworked),
        "indemnity_months": pays,
        "monthly_pay": monthly,
    }
    if not unworked:
        effect = EventEffect(
            decisions=[_decision(terms, "notice_worked", _ZERO, inputs)]
        )
    else:
        amount = money(monthly * pays * unworked / Decimal(period.counted))
        effect = _post(amount, terms, inputs, ctx, (), tfr=rules.tfr_base is True)
    effect.issues = [*effect.issues, *_week_issues(band, terms)]
    return effect


def _week_issues(band: NoticeBand, terms: NoticeTerms) -> tuple[CalculationIssue, ...]:
    """Return the week issue of a band in working days on an unstated week.

    Returns:
        :func:`_week_assumed` when it applies, else nothing.
    """
    return (_week_assumed(),) if band.working_days and terms.week_days is None else ()


def _week_assumed() -> CalculationIssue:
    """Return the notice that a six-day week was assumed for working days.

    Returns:
        A provisional issue whose message names
        ``Employment.full_time_week_days``: the amount stands, and a five-day
        week would pay the working days over 22, not 26.
    """
    return CalculationIssue(
        code="notice_week_days_assumed",
        message=(
            "the notice is in working days and the week is not stated "
            "(Employment.full_time_week_days): a six-day week is assumed; a "
            "five-day week pays the working days over 22, not 26"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability=NOTICE,
        cause=IssueCause.CONDITION,
    )


def _post(
    amount: Decimal,
    terms: NoticeTerms,
    inputs: _Inputs,
    ctx: _EventHandlerCtx,
    limitations: tuple[str, ...],
    *,
    tfr: bool,
) -> EventEffect:
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    treatment = _treatment_from_resolution(resolution)
    item = NoticeIndemnityItem(
        item_id=ctx.evt_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(1),
        amount=amount,
    )
    intent = PostingIntent(
        entry_id=f"notice_{ctx.evt_id}",
        source_item_id=ctx.evt_id,
        pay_item_kind=_KIND,
        account=AccountKind.CASH_EARNINGS,
        amount=amount,
        policy_decision_id=resolution.policy_id,
    )
    inps = amount if treatment.inps else _ZERO
    return EventEffect(
        items=[item],
        intents=[intent],
        inps_delta=inps,
        tfr_delta=amount if treatment.tfr and tfr else _ZERO,
        apart_inps_delta=inps,
        decisions=[_decision(terms, "notice_indemnity_due", amount, inputs)],
        limitations=limitations,
    )
