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

if TYPE_CHECKING:
    from ccnl_engine.termination.notice.inputs import NoticeIndemnityEvent
    from ccnl_engine.termination.notice.models import NoticeBand
    from ccnl_engine.termination.notice.services import NoticeTerms

__all__ = ["NOTICE", "_band", "_issue", "_unstated"]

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

    The role is asked when a band of the level for ``cause`` is for roles.

    Returns:
        The ``incomplete`` issue of a CCNL without notice, or of an unstated
        regime, service or role the bands depend on; ``None`` otherwise.
    """
    if terms.rules is None:
        return _issue(
            "notice_rule_missing",
            f"the CCNL ({terms.rule}) states no notice: the indemnity is not computed",
        )
    if terms.regime_unknown:
        return _issue(
            "notice_regime_unknown",
            "the CCNL sets the notice by the regime the employer applies "
            "(EmployerProfile.subsector), which is not stated",
            fact="subsector",
        )
    if terms.seniority is None:
        return _issue(
            "notice_seniority_unknown",
            "the notice band depends on the service of the worker, which "
            "Employment.seniority does not state: the indemnity is not computed",
            fact="seniority",
        )
    if terms.roles is None and any(
        terms.level in b.levels and cause in b.causes
        for b in terms.rules.bands
        if b.roles
    ):
        return _issue(
            "notice_roles_unknown",
            "the CCNL sets the notice of the level by the role of the worker "
            "(Employment.roles), which is not stated",
            fact="roles",
        )
    return None


def _band(
    event: NoticeIndemnityEvent, terms: NoticeTerms
) -> tuple[NoticeBand, int] | EventEffect:
    """Return the CCNL band of the worker and the months of service, or why not.

    Returns:
        The band and the months of service on the day of the act, or the
        ``incomplete`` issue that leaves the indemnity out.
    """
    missing = _unstated(terms)
    if missing is not None:
        return missing
    assert terms.rules is not None
    assert terms.seniority is not None
    months = terms.seniority.months_at(event.received_on)
    band = terms.rules.band(
        terms.level,
        TerminationCause.DISMISSAL,
        months,
        terms.category,
        terms.hired_on,
        terms.ground,
        part_month=terms.seniority.part_month_on(event.received_on),
        roles=terms.roles or frozenset(),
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
