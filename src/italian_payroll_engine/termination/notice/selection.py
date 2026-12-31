"""The notice band of a dismissal, or the issue that leaves its indemnity out."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.termination.death.rules import death_service_shortfall
from italian_payroll_engine.termination.notice.apprentice.rules import (
    apprentice_end_period,
)
from italian_payroll_engine.termination.notice.deferral.rules import deferred
from italian_payroll_engine.termination.notice.fixed_term.ratio.rules import (
    contract_band,
)
from italian_payroll_engine.termination.notice.fixed_term.rules import held_to_term
from italian_payroll_engine.termination.notice.ownership.rules import (
    after_ownership_change,
)
from italian_payroll_engine.termination.notice.protection.rules import (
    after_maternity,
    probation_period,
    probation_role_unknown,
)
from italian_payroll_engine.termination.notice.service.qualification import former_share
from italian_payroll_engine.termination.notice.service.rules import service_band
from italian_payroll_engine.termination.notice.training.rules import by_role
from italian_payroll_engine.termination.notice.workdays import period_of
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.termination.notice.band.models import NoticeBand
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.models import NoticeRules
    from italian_payroll_engine.termination.notice.rules import NoticePeriod
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = [
    "NOTICE",
    "_band",
    "_employer_period",
    "_issue",
    "_unstated",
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
    if terms.regime_unknown:
        return _issue(
            "notice_regime_unknown",
            "the CCNL sets the notice by the regime the employer applies "
            "(EmployerProfile.subsector), which is not stated",
            fact="subsector",
        )
    if terms.rules is None:
        return _issue(
            "notice_rule_missing",
            f"the CCNL ({terms.rule}) states no notice: the indemnity is not computed",
        )
    rules = terms.rules
    if rules.fixed_term_contract_notice is not None and terms.fixed_term is not None:
        if terms.hired_on is None:
            return _issue(
                "notice_contract_start_unknown",
                "the start of the fixed-term contract "
                "(EmploymentPeriod.started_on) is not stated",
            )
        if terms.fixed_term.term_ends_on is None:
            return _issue(
                "notice_contract_end_unknown",
                "the agreed end of the fixed-term contract "
                "(FixedTerm.term_ends_on) is not stated",
                fact="term_ends_on",
            )
        if terms.fixed_term.term_ends_on < terms.hired_on:
            return _issue(
                "notice_contract_dates_invalid",
                "the agreed end of the fixed-term contract precedes its start",
                fact="term_ends_on",
            )
    questions = (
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
            terms.seniority is not None
            and terms.seniority.operaio_months is None
            and former_share(rules, terms) is not None,
            "notice_former_service_unknown",
            "the notice credits part of the former operaio service; state "
            "SeniorityFact.operaio_months, or zero for none",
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
    minimum = terms.rules.death_minimum_service_years
    eligible = (
        cause is TerminationCause.DEATH
        and terms.hired_on is not None
        and death_service_shortfall(
            minimum,
            terms.hired_on,
            event.received_on,
            permanent=terms.permanent,
            probation_until=terms.probation_until,
        )
        and terms.eligible_death_survivor is True
    )
    band, months = service_band(
        terms,
        cause if own else TerminationCause.DISMISSAL,
        event.received_on,
        terms.ground,
        event.conventional_seniority_months,
        minimum_months=minimum * 12 if eligible and minimum is not None else None,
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


def schedule_issue(band: NoticeBand, terms: NoticeTerms) -> EventEffect | None:
    """Ask for actual daily hours before pricing a contractual weekly notice.

    Returns:
        The missing-fact issue when needed, otherwise ``None``.
    """
    pattern = terms.work_pattern
    if band.scheduled_hours and (pattern is None or pattern.weekday_hours is None):
        return _issue(
            "notice_work_pattern_unknown",
            "the notice requires the scheduled hours of each weekday "
            "(Employment.work_pattern.weekday_hours), which are not stated",
            fact="work_pattern",
        )
    return None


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
    rule = present(terms.rules).fixed_term_contract_notice
    if rule is not None and terms.fixed_term is not None:
        band = (
            contract_band(
                band,
                rule,
                present(terms.hired_on),
                present(terms.fixed_term.term_ends_on),
                cause,
            )
            or band
        )
    band = after_ownership_change(after_maternity(band, event, terms), event, terms)
    starts = present(terms.rules).start_of(band, event.received_on)
    period = deferred(
        lambda day: period_of(
            band,
            day,
            starts,
            terms.week_days,
            terms.holidays,
            terms.absences,
            work_pattern=terms.work_pattern,
        ),
        event.received_on,
        terms.deferral if cause is TerminationCause.DISMISSAL else (),
    )
    return period, months
