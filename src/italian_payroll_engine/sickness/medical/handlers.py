"""Medical-visit leave: hourly pay retained, whole-day sickness treatment."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.sickness.handlers import _handle_sickness_episode
from italian_payroll_engine.sickness.medical.services import (
    counts_appointments,
    hourly_visit_effect,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.leave.term.models import TermLeaveDates
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent


def _limit_issues(
    event: MedicalVisitEvent, limit: Decimal, section: str
) -> list[CalculationIssue]:
    """Report missing leave-bank facts or excess hours without inventing pay.

    Returns:
        Notices about unstated hours, a blocker on excess, or no issues.
    """
    asked = event.hours if event.hours is not None else event.daily_hours
    missing = []
    if event.used_hours is None:
        missing.append("used_hours")
    if asked is None:
        missing.append("daily_hours")
    if missing and limit:
        return [
            CalculationIssue(
                code="medical_visit_hours_unstated",
                message=(
                    f"State MedicalVisitEvent.{', '.join(missing)} to check "
                    f"the {section} "
                    "leave bank; only the certain monthly pay is posted"
                ),
                status=CalculationStatus.PROVISIONAL,
                capability="sickness",
                cause=IssueCause.CONDITION,
                blocks=False,
            )
        ]
    if limit:
        assert event.used_hours is not None
        assert asked is not None
        if event.used_hours + asked <= limit:
            return []
    return [
        CalculationIssue(
            code="medical_visit_hours_exceeded",
            message=(
                f"The {section} leave bank "
                f"is {limit} hours; {event.used_hours} "
                f"were used and {asked} are requested; the excess is not priced"
            ),
            status=CalculationStatus.INCOMPLETE,
            capability="sickness",
            cause=IssueCause.CONDITION,
        )
    ]


def visit_bank(
    clause: SicknessRules, share: Decimal, dates: TermLeaveDates | None, day: date
) -> tuple[Decimal, str, SourceLocation]:
    """Return the visit limit after part-time and agreed term adjustments.

    Returns:
        The limit, rule path and source applicable to the employment.
    """
    annual = present(clause.medical_visit_hours_limit) * share
    term = clause.medical_visit_fixed_term_bank
    if term is None or dates is None:
        location = present(present(clause.medical_visit_provenance).location)
        return annual, "work_rules.sickness_rules.medical_visit_hours_limit", location
    return (
        term.limit(annual, dates, day),
        "work_rules.sickness_rules.medical_visit_fixed_term_bank",
        present(term.provenance.location),
    )


def _stated_bank(
    clause: SicknessRules, share: Decimal, dates: TermLeaveDates | None, day: date
) -> tuple[Decimal, str, SourceLocation, list[CalculationIssue]]:
    """Keep the full annual bank, and ask for the term, when it is undated.

    Returns:
        The limit, rule path, source and a nonblocking notice on missing dates.
    """
    try:
        return *visit_bank(clause, share, dates, day), []
    except MissingRequiredFactError:
        notice = CalculationIssue(
            code="medical_visit_term_unstated",
            message=(
                "State EmploymentPeriod.started_on and FixedTerm.term_ends_on or "
                "planned_months: the visit hours of a fixed term depend on them; "
                "the whole annual leave bank is used"
            ),
            status=CalculationStatus.PROVISIONAL,
            capability="sickness",
            cause=IssueCause.CONDITION,
            blocks=False,
        )
        return *visit_bank(clause, share, None, day), [notice]


def handle_medical_visit(
    event: MedicalVisitEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Compute one visit without cutting hourly accessory pay.

    Returns:
        Sickness pay for a full day, or unchanged monthly pay for hours,
        with notices when the leave-bank facts are not supplied.
    """
    rules = ctx.sickness.rules
    clause = None if rules is None else rules.ccnl
    if (
        clause is None
        or clause.medical_visit_hours_limit is None
        or clause.medical_visit_provenance is None
        or (
            clause.medical_visit_level_codes
            and ctx.hourly.level_code not in clause.medical_visit_level_codes
        )
    ):
        return EventEffect(
            issues=[
                CalculationIssue(
                    code="medical_visit_rule_unavailable",
                    message=(
                        "No medical-visit leave rule applies to this worker; "
                        "no leave is priced"
                    ),
                    status=CalculationStatus.INCOMPLETE,
                    capability="sickness",
                    cause=IssueCause.RULE,
                )
            ]
        )
    assert rules is not None
    counts = counts_appointments(ctx.sickness)
    share = rules.worker.hours_share if counts else Decimal(1)
    limit, path, source, undated = _stated_bank(
        clause, share, ctx.fixed_term_leave, event.event_date
    )
    issues = undated + _limit_issues(event, limit, source.section or "the clause")
    if any(issue.blocks for issue in issues):
        return EventEffect(issues=issues)
    daily = event.hours is None
    if daily:
        sick = SicknessEpisode(
            f"visit_{event.event_date.isoformat()}", event.event_date, event.event_date
        )
        effect = _handle_sickness_episode(sick, ctx)
    elif counts:
        effect = hourly_visit_effect(event, ctx, rules)
    else:
        effect = EventEffect()
    effect.issues.extend(issues)
    effect.decisions.append(
        CalculationDecision(
            capability="sickness",
            status=CalculationStatus.FINAL,
            reason_code="medical_visit_daily" if daily else "medical_visit_hourly",
            rule=f"{ctx.hourly.ruleset}:{path}",
            rule_version=ctx.hourly.version,
            source=source,
            inputs={
                "day": event.event_date.isoformat(),
                "hours": event.hours or Decimal(0),
                "hours_limit": limit,
            },
            amount=effect.deducted if counts and not daily else None,
        )
    )
    return effect
