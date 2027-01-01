"""The notice of a new parent, of a housed worker and within the probation.

No notice is owed within the probation (art. 2096 c.c.), unless the CCNL gives
some workers one (:class:`~.models.ProbationNotice`).  A dismissal soon after
the maternity leave may have a longer notice (``doubled_after_maternity_days``),
and so may a worker who has a dwelling of the employer (``housed_bands``,
:func:`housed_notice`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.rules import notice_period
from italian_payroll_engine.termination.notice.types import NoticeStart
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.employment.lodging.inputs import ServiceLodging
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.models import NoticeRules
    from italian_payroll_engine.termination.notice.rules import NoticePeriod
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = [
    "PROBATION",
    "after_maternity",
    "halved_housed_notice",
    "housed_notice",
    "in_probation",
    "nil_reason",
    "probation_period",
    "probation_role_unknown",
    "protected_reading",
]

#: Reason of a nil decision within the probation.
PROBATION = "notice_not_owed_in_probation"


def housed_notice(
    rules: NoticeRules | None, lodging: ServiceLodging | None
) -> NoticeRules | None:
    """Return the notice of a worker who has an independent dwelling.

    Lavoro domestico art. 40 c. 3: "Per i portieri privati, custodi di villa ed
    altri dipendenti che usufruiscono con la famiglia di alloggio indipendente
    di proprietà del datore di lavoro, e/o messo a disposizione dal medesimo".

    Returns:
        ``rules`` with its ``housed_bands`` in place of its bands, not doubled
        after a maternity leave, when ``Employment.service_lodging`` states a
        lodging; else ``rules``.
    """
    if rules is None or lodging is None or not rules.housed_bands:
        return rules
    update = {"bands": rules.housed_bands, "doubled_after_maternity_days": None}
    return rules.model_copy(update=update)


def halved_housed_notice(rules: NoticeRules) -> NoticeRules | None:
    """Return the notice of a housed worker with half its days.

    Returns:
        ``rules`` with half the days of each band when its bands are those
        of :func:`housed_notice`, else ``None``.
    """
    if rules.bands != rules.housed_bands:
        return None
    bands = tuple(b.model_copy(update={"days": b.days // 2}) for b in rules.bands)
    return rules.model_copy(update={"bands": bands})


def in_probation(event: NoticeIndemnityEvent, terms: NoticeTerms) -> bool:
    """Whether the act was received within the stated probation.

    Returns:
        ``True`` when ``probation_until`` is stated and the act falls on or
        before it.
    """
    until = terms.probation_until
    return until is not None and event.received_on <= until


def _probation_notice(terms: NoticeTerms, cause: TerminationCause) -> bool:
    """Return whether the CCNL may owe a notice within the probation.

    Returns:
        ``True`` on a dismissal without just cause, or a resignation of a
        clause of both parties, under a CCNL with the clause, for a worker who
        holds its role, if it has one, or states no roles.
    """
    clause = None if terms.rules is None else terms.rules.probation_notice
    if clause is None or terms.just_cause is not False:
        return False
    if cause is TerminationCause.RESIGNATION:
        owed = clause.both_parties
    else:
        owed = cause is TerminationCause.DISMISSAL
    return owed and (
        clause.role is None or terms.roles is None or clause.role in terms.roles
    )


def nil_reason(
    event: NoticeIndemnityEvent, terms: NoticeTerms, cause: TerminationCause
) -> str | None:
    """Return why neither party owes the notice, whatever the band.

    Returns:
        The reason of the nil decision, ``None`` when the notice of the CCNL
        is to be read.
    """
    if in_probation(event, terms) and not _probation_notice(terms, cause):
        return PROBATION
    rules = terms.rules
    if (
        rules is not None
        and rules.incapacity_resignation_without_notice
        and cause is TerminationCause.RESIGNATION
        and terms.ground is DismissalGround.INCAPACITY
    ):
        return "notice_excluded_on_incapacity_resignation"
    if cause is TerminationCause.DISMISSAL and rules is not None:
        role = rules.dismissal_without_notice_role
        if role in (terms.roles or ()):
            return "notice_excluded_on_dismissal"
    return None


def probation_role_unknown(event: NoticeIndemnityEvent, terms: NoticeTerms) -> bool:
    """Return whether the notice within the probation needs the roles.

    Returns:
        ``True`` on an act within the probation of a worker whose roles are
        not stated, for a clause of a role; the caller has ruled out
        :func:`nil_reason`.
    """
    clause = None if terms.rules is None else terms.rules.probation_notice
    by_role = clause is None or clause.role is not None
    return by_role and in_probation(event, terms) and terms.roles is None


def probation_period(
    event: NoticeIndemnityEvent, terms: NoticeTerms, cause: TerminationCause
) -> NoticePeriod | None:
    """Return the notice of an act within the probation, if any.

    The caller has ruled out :func:`nil_reason`.

    Returns:
        The calendar days of the clause from the day after the act;
        ``None`` without the clause or after the probation.
    """
    clause = None if terms.rules is None else terms.rules.probation_notice
    if clause is None or not in_probation(event, terms):
        return None
    band = NoticeBand(levels=(terms.level,), causes=(cause,), days=clause.days)
    return notice_period(band, event.received_on, NoticeStart.DAY_AFTER)


def protected_reading(terms: NoticeTerms, amount: Decimal) -> list[CalculationIssue]:
    """Return the notice on an indemnity the text leaves open.

    Lavoro domestico art. 25 c. 1 applies the law on maternity "con le
    limitazioni ivi indicate": D.Lgs. 151/2001 art. 55 c. 1 gives the
    indemnity, art. 62 c. 1 does not name that article for domestic work.
    The caller has an ``amount`` the employer owes.

    Returns:
        A notice that does not block, with both amounts, on a resignation in
        the protected period of a parent; nothing with a stated just cause,
        which is owed the indemnity by any reading, nor in another CCNL.
    """
    if (
        terms.ended_by is not TerminationCause.RESIGNATION
        or not terms.protected_parent
        or terms.just_cause is True
        or not present(terms.rules).protected_resignation_is_reading
    ):
        return []
    return [
        CalculationIssue(
            code="notice_protected_resignation_reading",
            capability="termination_notice",
            message=(
                f"{amount} is paid as the notice indemnity of a resignation in "
                "the protected period of a parent (D.Lgs. 151/2001 art. 55 c. "
                "1): the CCNL applies the law on maternity 'con le limitazioni "
                "ivi indicate', and art. 62 of the decree does not name art. 55 "
                "for domestic work; by that reading 0.00 is owed"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            blocks=False,
        )
    ]


def after_maternity(
    band: NoticeBand, event: NoticeIndemnityEvent, terms: NoticeTerms
) -> NoticeBand:
    """Return the band of a dismissal soon after the maternity leave.

    Lavoro domestico art. 40 c. 2: "I termini di preavviso di cui al comma
    precedente saranno raddoppiati nell'eventualità in cui il datore di lavoro
    intimi il licenziamento prima del trentunesimo giorno successivo al
    termine del congedo per maternità".  The terms of the clause before it are
    those of every worker, not of a housed one (:func:`housed_notice`).

    Returns:
        ``band`` with twice its months and days when the act is received
        within the days of the clause after the end of the leave the event
        states; else ``band``.
    """
    days = None if terms.rules is None else terms.rules.doubled_after_maternity_days
    ended = event.maternity_leave_ended_on
    if days is None or ended is None:
        return band
    if (event.received_on - ended).days > days:
        return band
    return band.model_copy(update={"months": band.months * 2, "days": band.days * 2})
