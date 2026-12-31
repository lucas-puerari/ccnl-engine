"""Take the sickness rules a CCNL sets apart for the worker of the run."""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.integration.models import (
    SicknessRules,
    SicknessRulesChange,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employer.inputs import EmployerProfile
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.run.types import PeriodId

__all__ = [
    "section_issue",
    "section_unstated",
    "with_sickness_in_force",
    "with_sickness_variant",
]


def section_unstated(ccnl: CCNL, employer: EmployerProfile) -> bool:
    """Whether ``ccnl`` pays a legacy section's sickness apart, section unstated.

    Returns:
        True when the CCNL has ``legacy_section_sickness_rules`` and the
        employer leaves ``legacy_section_applicable`` unstated.
    """
    work = ccnl.work_rules
    return (
        work is not None
        and work.legacy_section_sickness_rules is not None
        and employer.legacy_section_applicable is None
    )


def section_issue() -> CalculationIssue:
    """Return the missing fact of an unstated legacy section in sickness.

    Returns:
        A missing-fact issue on ``legacy_section_applicable``; the run pays
        the sickness of the section in force.
    """
    return CalculationIssue(
        code="missing_fact",
        message="The CCNL pays sickness by the section of the employer "
        "(EmployerProfile.legacy_section_applicable), which is not stated: "
        "the run pays the section in force, not the legacy one.",
        status=CalculationStatus.INCOMPLETE,
        fact="legacy_section_applicable",
        capability="sickness",
        cause=IssueCause.FACT,
    )


def with_sickness_in_force(
    ccnl: CCNL, period_id: PeriodId, legacy_section: bool | None = None
) -> CCNL:
    """Return ``ccnl`` with the sickness rules of the month ``period_id``.

    An employer of the legacy section (``legacy_section`` true) takes the
    ``legacy_section_sickness_rules`` of the CCNL in place of its
    ``sickness_rules``, when it has them.

    Every rule of the CCNL, general, by category and of the apprentices,
    becomes the one of its dated changes in force on the last day of the
    month, retaining earlier serious-day bands for days before a change;
    the month an agreement takes effect in has the new rules
    (:meth:`~italian_payroll_engine.sickness.integration.models.SicknessRules.in_force`),
    before the employer's counting and the worker's kind select among them.

    Returns:
        ``ccnl`` unchanged when no rule has changes, else the copy.
    """
    work = ccnl.work_rules
    if work is None:
        return ccnl
    legacy = work.legacy_section_sickness_rules
    if legacy_section and legacy is not None:
        work = work.model_copy(update={"sickness_rules": legacy})
        ccnl = ccnl.model_copy(update={"work_rules": work})
    rules, apprentice = work.sickness_rules, work.apprentice_sickness_rules
    by_category, by_level = (
        work.sickness_rules_by_category,
        work.sickness_rules_by_level,
    )
    every = (
        rules,
        apprentice,
        *by_category.values(),
        *by_level.values(),
        *work.sickness_rules_by_role.values(),
        *work.apprentice_sickness_rules_by_category.values(),
    )
    if not any(r.changes for r in every if r is not None):
        return ccnl
    day = date(
        period_id.year,
        period_id.month,
        monthrange(period_id.year, period_id.month)[1],
    )
    update = {
        "sickness_rules": _dated_rules(rules, day),
        "apprentice_sickness_rules": _dated_rules(apprentice, day),
        "sickness_rules_by_category": {
            k: _dated_rules(r, day) for k, r in by_category.items()
        },
        "sickness_rules_by_level": {
            k: _dated_rules(r, day) for k, r in by_level.items()
        },
        "sickness_rules_by_role": {
            k: _dated_rules(r, day) for k, r in work.sickness_rules_by_role.items()
        },
        "apprentice_sickness_rules_by_category": {
            k: _dated_rules(r, day)
            for k, r in work.apprentice_sickness_rules_by_category.items()
        },
    }
    return ccnl.model_copy(update={"work_rules": work.model_copy(update=update)})


def _dated_rules(rules: SicknessRules | None, day: date) -> SicknessRules | None:
    """Select monthly rules, retaining dated serious-day bands when they change.

    Returns:
        The monthly rule, with its prior dated serious bands available for
        a sickness crossing a mid-month change; unchanged otherwise.
    """
    if rules is None:
        return None
    selected = rules.in_force(day)
    if not any(
        change.rules.serious_day_bands != rules.serious_day_bands
        for change in rules.changes
    ):
        return selected
    base = rules.model_copy(update={"changes": ()})
    return selected.model_copy(
        update={
            "changes": (
                SicknessRulesChange(valid_from=date.min, rules=base),
                *rules.changes,
            )
        }
    )


def _role_sickness(
    work: CCNLWorkRules, roles: frozenset[str] | None
) -> SicknessRules | None:
    """Return the one applicable sickness role rule, if any.

    Returns:
        The matching rule, or ``None`` for no role match.

    Raises:
        InvalidInputError: More than one sickness role applies.
    """
    matching = [
        work.sickness_rules_by_role[role]
        for role in sorted(roles or ())
        if role in work.sickness_rules_by_role
    ]
    if len(matching) > 1:
        msg = "more than one sickness role applies"
        raise InvalidInputError(msg, field="Employment.roles", feature="sickness")
    return matching[0] if matching else None


def with_sickness_variant(
    ccnl: CCNL,
    category: WorkerCategory | None,
    contract_type: object,
    level_code: str | None = None,
    roles: frozenset[str] | None = None,
) -> CCNL:
    """Return ``ccnl`` with the sickness and leave rules of the worker's kind.

    The leave rules of the worker's level in ``leave_rules_by_level``, else
    of the category in ``leave_rules_by_category``, replace ``leave_rules``;
    the injury rules specific to an apprentice, level, or category, in that
    order, replace those of ``insured_absence``;
    ``absence_rules_by_category`` those of the absences.

    A level of ``sickness_rules_by_level`` has its rules, its apprentices
    included (Commercio, annex 3 on the apprenticeship of the operatori di
    vendita, point 2: "lo stesso trattamento normativo previsto [...] dal
    Protocollo aggiuntivo"); an apprentice on a track of ``qualified_sickness``
    takes ``sickness_rules``, any other ``apprentice_sickness_rules``, else
    the rules of the category in ``sickness_rules_by_category`` (a permanent
    contract only, when the rules say so); a worker of no such kind keeps
    ``sickness_rules``.

    Returns:
        ``ccnl`` unchanged, or a copy whose ``sickness_rules`` are the rules
        of the worker's kind.
    """
    ccnl = _with_leave_of_kind(
        _with_injury_of_kind(
            _with_absence_of_kind(ccnl, category),
            category,
            level_code,
            apprentice=isinstance(contract_type, Apprentice),
        ),
        category,
        level_code,
    )
    work = ccnl.work_rules
    if work is None:
        return ccnl
    rules = _role_sickness(work, roles)
    if rules is None and level_code is not None:
        rules = work.sickness_rules_by_level.get(level_code)
    if rules is None and isinstance(contract_type, Apprentice):
        rules = _apprentice_rules(ccnl, work, contract_type, category)
    if rules is None and category is not None:
        rules = work.sickness_rules_by_category.get(category)
        if rules is not None and rules.permanent_only:
            rules = rules if isinstance(contract_type, Permanent) else None
    if rules is None:
        return ccnl
    return ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"sickness_rules": rules})}
    )


def _apprentice_rules(
    ccnl: CCNL,
    work: CCNLWorkRules,
    apprentice: Apprentice,
    category: WorkerCategory | None,
) -> SicknessRules | None:
    """Return the sickness rules of the track the apprentice names.

    Returns:
        ``sickness_rules`` without its exclusion of the apprentices on a
        track of ``qualified_sickness``, else ``apprentice_sickness_rules``.
    """
    qualified = any(
        track.name == apprentice.track and getattr(track, "qualified_sickness", False)
        for track in ccnl.apprenticeship
    )
    if qualified and work.sickness_rules is not None:
        return work.sickness_rules.model_copy(update={"apprentices_excluded": False})
    if category is not None and category in work.apprentice_sickness_rules_by_category:
        return work.apprentice_sickness_rules_by_category[category]
    return work.apprentice_sickness_rules


def _with_absence_of_kind(ccnl: CCNL, category: WorkerCategory | None) -> CCNL:
    """Return ``ccnl`` with the absence rules of the category.

    Returns:
        ``ccnl`` unchanged, or a copy whose ``absence_rules`` are the entry of
        ``absence_rules_by_category``.
    """
    work = ccnl.work_rules
    own = work and category and work.absence_rules_by_category.get(category)
    if not work or not own:
        return ccnl
    return ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"absence_rules": own})}
    )


def _with_injury_of_kind(
    ccnl: CCNL,
    category: WorkerCategory | None,
    level_code: str | None,
    *,
    apprentice: bool,
) -> CCNL:
    """Return ``ccnl`` with the injury rules specific to the worker, if any.

    Returns:
        ``ccnl`` unchanged, or a copy whose ``insured_absence.injury`` is the
        apprentice, level or category rule, in that order.
    """
    work = ccnl.work_rules
    if work is None or work.insured_absence is None:
        return ccnl
    injury = work.apprentice_injury_rules if apprentice else None
    if injury is None and level_code is not None:
        injury = work.injury_rules_by_level.get(level_code)
    if injury is None and category is not None:
        injury = work.injury_rules_by_category.get(category)
    if injury is None:
        return ccnl
    insured = work.insured_absence.model_copy(update={"injury": injury})
    work = work.model_copy(update={"insured_absence": insured})
    return ccnl.model_copy(update={"work_rules": work})


def _with_leave_of_kind(
    ccnl: CCNL, category: WorkerCategory | None, level_code: str | None
) -> CCNL:
    """Return ``ccnl`` with the leave rules of the level, else of the category.

    Returns:
        ``ccnl`` unchanged, or a copy whose ``leave_rules`` are the entry of
        ``leave_rules_by_level`` or ``leave_rules_by_category``.
    """
    work = ccnl.work_rules
    if work is None:
        return ccnl
    leave = None if level_code is None else work.leave_rules_by_level.get(level_code)
    if leave is None and category is not None:
        leave = work.leave_rules_by_category.get(category)
    if leave is None:
        return ccnl
    return ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"leave_rules": leave})}
    )
