"""The notice band of a dismissal, or the issue that leaves its indemnity out."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.event.handlers import EventEffect
from ccnl_engine.termination.notice.apprentice.rules import apprentice_end_period
from ccnl_engine.termination.notice.deferral.rules import deferred
from ccnl_engine.termination.notice.fixed_term.rules import held_to_term
from ccnl_engine.termination.notice.protection.rules import (
    after_maternity,
    probation_period,
    probation_role_unknown,
)
from ccnl_engine.termination.notice.service.rules import service_band
from ccnl_engine.termination.notice.training.rules import by_role
from ccnl_engine.termination.notice.workdays import period_of
from ccnl_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.termination.notice.band.models import NoticeBand
    from ccnl_engine.termination.notice.inputs import NoticeIndemnityEvent
    from ccnl_engine.termination.notice.models import NoticeRules
    from ccnl_engine.termination.notice.rules import NoticePeriod
    from ccnl_engine.termination.notice.services import NoticeTerms

__all__ = [
    "NOTICE",
    "_band",
    "_employer_period",
    "_issue",
    "_unstated",
    "_week_issues",
]

_DISMISSAL = TerminationCause.DISMISSAL
#: Capability of the notice indemnity.
NOTICE = "termination_notice"


def _issue(code: str, message: str, *, fact: str | None = None) -> EventEffect:
    return EventEffect(
        issues=[
            CalculationIssue(
                code=code,
                message=message,
                status=CalculationStatus.INCOMPLETE,
                capability=NOTICE,
                fact=fact,
                cause=IssueCause.RULE,
            )
        ]
    )


def _unstated(
    terms: NoticeTerms, cause: TerminationCause = TerminationCause.DISMISSAL
) -> EventEffect | None:
    """Return the issue of a notice the run cannot select a band of, or ``None``.

    The role is asked when the notice of the level for ``cause`` is by role;
    the weekly hours when some band is for some hours; the category when
    every band open to the worker is for some; the training hours on a
    resignation the training of the level lengthens; the term of a
    fixed-term contract the notice may not run past.

    Returns:
        The ``incomplete`` issue of a CCNL without notice, or of an unstated
        regime, service or role the bands depend on; ``None`` otherwise.
    """
    if terms.rules is None:
        return _issue(
            "notice_rule_missing",
            f"the CCNL ({terms.rule}) states no notice: the indemnity is not computed",
        )
    rules = terms.rules
    questions = (
        (
            terms.regime_unknown,
            "notice_regime_unknown",
            (
                "the CCNL sets the notice by the regime the employer applies "
                "(EmployerProfile.subsector), which is not stated"
            ),
            "subsector",
        ),
        (
            terms.seniority is None,
            "notice_seniority_unknown",
            (
                "the notice band depends on the service of the worker, which "
                "Employment.seniority does not state: the indemnity is not computed"
            ),
            "seniority",
        ),
        (
            terms.weekly_hours is None and rules.by_hours,
            "notice_weekly_hours_unknown",
            (
                "the CCNL sets the notice by the weekly hours of the worker "
                "(Employment.weekly_hours), which are not stated"
            ),
            "weekly_hours",
        ),
        (
            terms.roles is None and by_role(rules, terms, cause),
            "notice_roles_unknown",
            (
                "the CCNL sets the notice of the level by the role of the worker "
                "(Employment.roles), which is not stated"
            ),
            "roles",
        ),
        (
            cause is TerminationCause.RESIGNATION
            and terms.training_hours is None
            and any(
                e.concerns(terms.level, terms.category)
                for e in rules.training_extensions
            ),
            "notice_training_unknown",
            (
                "the CCNL lengthens the resignation notice after the training "
                "the employer gave (EmploymentPeriod.training_hours), which is "
                "not stated"
            ),
            "training_hours",
        ),
        (
            cause is TerminationCause.RESIGNATION
            and held_to_term(rules, terms.fixed_term)
            and present(terms.fixed_term).term_ends_on is None,
            "notice_term_unknown",
            (
                "the notice of a fixed-term worker who resigns may not run past "
                "the agreed term (FixedTerm.term_ends_on), which is not stated"
            ),
            "term_ends_on",
        ),
        (
            terms.category is None and _by_category(rules, terms, cause),
            "notice_category_unknown",
            (
                "the CCNL sets the notice of the level by the category of the "
                "worker (Employment.category), which is not stated"
            ),
            "category",
        ),
    )
    return next(
        (
            _issue(code, message, fact=fact)
            for asked, code, message, fact in questions
            if asked
        ),
        None,
    )


def _by_category(
    rules: NoticeRules, terms: NoticeTerms, cause: TerminationCause
) -> bool:
    """Return whether every band open to the worker for ``cause`` names categories.

    A band of a role the worker does not hold is not open to him (Vetro art.
    73: the qualifica speciale of level E beside its operai and impiegati).

    Returns:
        ``True`` when the level has bands for ``cause`` and each is for some
        categories (Tabacco art. 39: level 3B holds impiegati and operai).
    """
    held = terms.roles or frozenset()
    mine = [
        b
        for b in rules.bands
        if terms.level in b.levels
        and cause in b.causes
        and (not b.roles or not held.isdisjoint(b.roles))
    ]
    return bool(mine) and all(b.categories for b in mine)


def _band(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    cause: TerminationCause = TerminationCause.DISMISSAL,
) -> tuple[NoticeBand, int] | EventEffect:
    """Return the CCNL band of the worker and the months of service, or why not.

    A death takes the band the CCNL sets for it (FISM art. 90: "una indennità
    pari a due mensilità", for the levels whose notice is shorter), else that
    of the dismissal (art. 2122 c.c.).

    Returns:
        The band and the months of service on the day of the act, or the
        ``incomplete`` issue that leaves the indemnity out.
    """
    missing = _unstated(terms)
    if missing is not None:
        return missing
    assert terms.rules is not None
    own = any(cause in b.causes and terms.level in b.levels for b in terms.rules.bands)
    band, months = service_band(
        terms,
        cause if own else TerminationCause.DISMISSAL,
        event.received_on,
        terms.ground,
        event.conventional_seniority_months,
    )
    if band is None and terms.ground is None and terms.rules.grounded:
        return _issue(
            "notice_dismissal_ground_unknown",
            "the CCNL sets the notice of a dismissal by its ground "
            "(EmploymentPeriod.dismissal_ground), which is not stated",
            fact="dismissal_ground",
        )
    if band is None:
        return _issue(
            "notice_band_missing",
            f"the CCNL notice has no band for level {terms.level}: the "
            "indemnity is not computed",
        )
    return band, months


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


def _employer_period(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    cause: TerminationCause,
    ended: date,
) -> tuple[NoticePeriod, int | str] | EventEffect:
    """Return the notice the employer owes and the service it is read on.

    Returns:
        The notice within the probation or at the end of an apprenticeship
        (no service read), else that of the band of the service, or the
        effect of a missing fact.
    """
    if probation_role_unknown(event, terms):
        return _issue(
            "notice_probation_role_unknown",
            "the CCNL gives some workers a notice within the probation, by a "
            "role (Employment.roles) which is not stated",
            fact="roles",
        )
    on_probation = probation_period(event, terms, cause)
    if on_probation is not None:
        return on_probation, "probation"
    special = apprentice_end_period(event, terms, cause, ended)
    if special is not None:
        return special, "apprentice_end"
    found = _band(
        event, terms, cause if cause is TerminationCause.DEATH else _DISMISSAL
    )
    if isinstance(found, EventEffect):
        return found
    band, months = found
    band = after_maternity(band, event, terms)
    starts = present(terms.rules).start_of(band, event.received_on)
    period = deferred(
        lambda day: period_of(
            band, day, starts, terms.week_days, terms.holidays, terms.absences
        ),
        event.received_on,
        terms.deferral if cause is TerminationCause.DISMISSAL else (),
    )
    return period, months
