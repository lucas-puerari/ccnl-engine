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

from calendar import monthrange
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.termination.death.rules import (
    death_service_shortfall,
    survivor_unknown,
)
from italian_payroll_engine.termination.notice.band.services import (
    NOTICE,
    _issue,
    _unstated,
    schedule_issue,
)
from italian_payroll_engine.termination.notice.debt.rules import worker_debt_effect
from italian_payroll_engine.termination.notice.early_end.rules import owed_period
from italian_payroll_engine.termination.notice.end.exemption.handlers import (
    exempt_ending,
)
from italian_payroll_engine.termination.notice.end.validators import checked_end
from italian_payroll_engine.termination.notice.fixed_term.handlers import (
    handle_fixed_term_end,
)
from italian_payroll_engine.termination.notice.intermittent.rules import (
    intermittent_notice,
)
from italian_payroll_engine.termination.notice.ownership.handlers import (
    ownership_change_effect,
)
from italian_payroll_engine.termination.notice.posting.services import decided, post
from italian_payroll_engine.termination.notice.protection.rules import (
    nil_reason,
    protected_reading,
)
from italian_payroll_engine.termination.notice.resignation.handlers import (
    add_resignation_award,
    resignation_terms,
    retirement_issues,
)
from italian_payroll_engine.termination.notice.resignation.rules import (
    resignation_period,
)
from italian_payroll_engine.termination.notice.service.qualification.rules import (
    assumed_service_issues,
)
from italian_payroll_engine.termination.notice.week.pay.rules import pay_basis
from italian_payroll_engine.termination.notice.week.rules import week_issues
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.posting.services import Inputs
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["NOTICE", "_handle_notice_indemnity"]

_ZERO = Decimal(0)
_WITH_JUST_CAUSE = frozenset({TerminationCause.DISMISSAL, TerminationCause.RESIGNATION})


def _cause(terms: NoticeTerms) -> tuple[TerminationCause, bool | None] | EventEffect:
    """Return how the employment ends, or the fact it misses.

    Returns:
        The cause and the just cause, or the ``missing_fact`` issue of
        ``ended_by``, or of ``just_cause`` on a dismissal or a resignation.
        A resignation in the protected period of a parent counts as one for
        just cause: "la lavoratrice ha diritto alle indennità previste [...]
        per il caso di licenziamento" and "non sono tenuti al preavviso"
        (D.Lgs. 151/2001 art. 55 c. 1).
    """
    cause = terms.ended_by
    if cause is None:
        return _issue(
            "notice_cause_unknown",
            "who owes the notice depends on how the employment ends "
            "(EmploymentPeriod.ended_by), which is not stated",
            fact="ended_by",
        )
    if cause is TerminationCause.RESIGNATION and terms.protected_parent:
        return cause, True
    if cause in _WITH_JUST_CAUSE and terms.just_cause is None:
        return _issue(
            "notice_just_cause_unknown",
            f"a {cause.value} owes the notice according to its just cause "
            "(EmploymentPeriod.just_cause), which is not stated",
            fact="just_cause",
        )
    return cause, terms.just_cause


def _not_owed(
    cause: TerminationCause, terms: NoticeTerms, inputs: Inputs, unworked: int | None
) -> EventEffect:
    """Return the effect of a termination whose notice the employer does not owe.

    Returns:
        A resignation without the band of the level: its issue; worked in
        full, or another cause, a nil decision.
    """
    if cause is TerminationCause.RESIGNATION and unworked is None:
        ratio = None if terms.rules is None else terms.rules.fixed_term_contract_notice
        if (
            ratio is not None
            and terms.fixed_term is not None
            and terms.hired_on is not None
            and terms.fixed_term.term_ends_on is not None
            and (terms.fixed_term.term_ends_on - terms.hired_on).days + 1
            < ratio.contract_days
        ):
            return EventEffect(
                decisions=[decided(terms, "notice_not_owed", _ZERO, inputs)]
            )
        return _issue(
            "notice_band_missing",
            f"the CCNL notice has no resignation band for level {terms.level}: "
            "whether the worker owes an indemnity is not computed",
        )
    reason = "notice_worked" if unworked == 0 else "notice_not_owed"
    return EventEffect(decisions=[decided(terms, reason, _ZERO, inputs)])


def _resignation(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    inputs: Inputs,
    ended: date,
    cause: TerminationCause,
) -> EventEffect:
    """Return the effect of a termination the employer owes no notice for.

    A resignation first needs the facts its band depends on: a CCNL notice,
    the service and the role when a resignation band of the level is for
    roles.

    Returns:
        The debt of the worker (:func:`worker_debt_effect`) on a resignation
        with a band, else the effect of :func:`_not_owed`, with the week
        issue when the band counts working days on an unstated week.
    """
    if cause is TerminationCause.RESIGNATION:
        missing = _unstated(terms, cause)
        if missing is not None:
            return missing
    period = resignation_period(event, terms)
    if cause is TerminationCause.RESIGNATION and period is not None:
        effect = worker_debt_effect(event, terms, inputs, period, ended)
    else:
        unworked = None if period is None else period.unworked_days(ended)
        effect = _not_owed(cause, terms, inputs, unworked)
    if period is not None:
        effect.issues = [*effect.issues, *week_issues(period.band, terms)]
        if cause is TerminationCause.RESIGNATION:
            effect.issues += assumed_service_issues(terms)
    return effect


def _protected_resignation(
    event: NoticeIndemnityEvent,
    ctx: _EventHandlerCtx,
    terms: NoticeTerms,
    cause: TerminationCause,
    ended: date,
    inputs: Inputs,
) -> EventEffect | None:
    """Settle a certified protected resignation at the end of the month.

    Returns:
        The settlement when the clause applies, otherwise ``None``.
    """
    if not (
        cause is TerminationCause.RESIGNATION
        and terms.protected_parent
        and terms.rules is not None
        and terms.rules.protected_resignation_month_end
        and event.protected_resignation_certified
    ):
        return None
    last = ended.replace(day=monthrange(ended.year, ended.month)[1])
    days = 0 if ended == last else 30 - ended.day
    inputs |= {
        "notice_last_day": last.isoformat(),
        "unworked_days": str(days),
        "monthly_pay": terms.monthly,
    }
    amount = money(terms.monthly * Decimal(days) / Decimal(30))
    if days:
        return post(amount, terms, inputs, ctx, (), tfr=True)
    return EventEffect(decisions=[decided(terms, "notice_worked", _ZERO, inputs)])


def _owed_notice(
    event: NoticeIndemnityEvent,
    ctx: _EventHandlerCtx,
    terms: NoticeTerms,
    stated: tuple[TerminationCause, bool | None],
    ended: date,
    inputs: Inputs,
) -> EventEffect:
    """Settle a notice period or its resignation alternative.

    Returns:
        The effect of the unworked period, or the applicable alternative.
    """
    cause, just_cause = stated
    found = (
        intermittent_notice(event, terms, stated, inputs, ctx)
        or ownership_change_effect(event, terms, ended, cause, ctx)
        or owed_period(event, terms, (cause, just_cause), ended)
    )
    if found is None:
        return _resignation(event, terms, inputs, ended, cause)
    if isinstance(found, EventEffect):
        return found
    period, months = found
    rules, band = present(terms.rules), period.band
    missing = schedule_issue(band, terms)
    if missing is not None:
        return missing
    pays, unworked, total = pay_basis(period, terms, ended)
    monthly = terms.monthly_with_ratei
    inputs |= {
        "months_of_service": str(months),
        "notice_first_day": period.first_day.isoformat(),
        "notice_last_day": period.last_day.isoformat(),
        "notice_days": str(period.days),
        "unworked_days": str(period.unworked_days(ended)),
        "indemnity_months": pays,
        "monthly_pay": monthly,
    }
    if band.scheduled_hours:
        inputs["unworked_hours"] = unworked
    if not unworked:
        effect = EventEffect(decisions=[decided(terms, "notice_worked", _ZERO, inputs)])
    else:
        amount = money(monthly * pays * unworked / total)
        effect = post(amount, terms, inputs, ctx, (), tfr=rules.in_tfr_base(band))
        effect.issues = protected_reading(terms, amount)
    effect.issues = [
        *effect.issues,
        *week_issues(band, terms),
        *assumed_service_issues(terms),
    ]
    return effect


def _handle_notice_indemnity(
    event: NoticeIndemnityEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the indemnity of the notice not given, when the employer owes it.

    A resignation after a change of ownership may have its own
    (:mod:`.ownership.handlers`).

    Returns:
        The effect; a fixed-term resignation with a notice is no early end.
    """
    terms = present(ctx.notice)  # built by the run
    exempt = exempt_ending(event, terms, ctx)
    if exempt is not None:
        return exempt
    if (
        terms.fixed_term is not None
        and not terms.permanent
        and terms.rules is not None
        and terms.rules.fixed_term_end is not None
    ):
        return handle_fixed_term_end(event, terms, ctx)
    ended = checked_end(event, terms, ctx)
    stated = _cause(terms)
    if isinstance(stated, EventEffect):
        return stated
    cause, _ = stated
    inputs: Inputs = {
        "cause": cause.value,
        "just_cause": str(terms.just_cause).lower(),
        "received_on": event.received_on.isoformat(),
        "ended_on": ended.isoformat(),
    }
    if terms.protected_parent and cause is TerminationCause.RESIGNATION:
        inputs["protected_period"] = "true"
    protected = _protected_resignation(event, ctx, terms, cause, ended, inputs)
    if protected is not None:
        return protected
    nil = nil_reason(event, terms, cause)
    if nil is not None:
        return EventEffect(decisions=[decided(terms, nil, _ZERO, inputs)])
    terms, award = resignation_terms(event, terms, cause)
    effect = _owed_notice(event, ctx, terms, stated, ended, inputs)
    if award is not None:
        add_resignation_award(effect, award, terms, ended, ctx)
        effect.issues.extend(retirement_issues(event))
    minimum = None if terms.rules is None else terms.rules.death_minimum_service_years
    if (
        cause is TerminationCause.DEATH
        and terms.hired_on is not None
        and death_service_shortfall(
            minimum,
            terms.hired_on,
            ended,
            permanent=terms.permanent,
            probation_until=terms.probation_until,
        )
        and terms.eligible_death_survivor is None
    ):
        effect.issues.append(survivor_unknown("termination_notice"))
    return effect
