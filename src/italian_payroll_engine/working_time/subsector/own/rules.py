"""The parameters, work rules and allowances a sub-sector sets in place of the CCNL."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.fourteenth.models import months_for
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.subsector.accrual.rules import (
    hourly_leave,
    ratei_update,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.compensation.models import CCNLParameters, Level
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.working_time.subsector.models import SubsectorRules

__all__ = ["own_levels", "own_months", "own_parameters", "own_work_rules"]

# Those a CCNL that is not of the dirigenti covers.
_COVERED = (WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO)


def own_levels(levels: tuple[Level, ...], rules: SubsectorRules) -> tuple[Level, ...]:
    """Return the levels with the allowances the sub-sector sets in their place.

    Returns:
        ``levels``, those of ``rules.allowances_by_level`` paying the
        allowances listed there and no other.
    """
    own = rules.allowances_by_level
    return tuple(
        level.model_copy(update={"fixed_allowances": own[level.code]})
        if level.code in own
        else level
        for level in levels
    )


def _own_divisor(
    rules: SubsectorRules, category: WorkerCategory | None
) -> TimeSeries | None:
    """Return the hourly divisor the sub-sector sets for the worker.

    Returns:
        The one of ``category``; when it is not stated, the one all the
        categories share (Chimica art. 16, Abrasivi: 173), ``None`` otherwise.
    """
    divisors = rules.hourly_divisor_by_category
    if category is not None:
        return divisors.get(category)
    if any(c not in divisors for c in _COVERED):
        return None
    first, *others = (divisors[c] for c in _COVERED)
    dated = [(p.valid_from, p.valid_until, p.value) for p in first.periods]
    same = all(
        [(p.valid_from, p.valid_until, p.value) for p in o.periods] == dated
        for o in others
    )
    return first if same else None


def own_months(rules: SubsectorRules, headcount: int | None) -> TimeSeries | None:
    """Return the monthly payments the sub-sector sets for the employer.

    Returns:
        Those of its size, else those of every size; ``None`` to keep the
        CCNL's.
    """
    sized = months_for(rules.additional_months_by_headcount, headcount)
    return rules.additional_months if sized is None else sized


def own_parameters(
    parameters: CCNLParameters,
    rules: SubsectorRules,
    category: WorkerCategory | None,
    headcount: int | None = None,
) -> dict[str, object]:
    """Return the CCNL parameters the sub-sector sets in their place.

    Returns:
        The hourly divisor of ``category``, the extra months (those of a firm of
        ``headcount`` employees, when they depend on it), their hours and month
        rule, the gratifica feriale and the ratei by the hour, those set alone.
    """
    own = {
        "hourly_divisor": _own_divisor(rules, category),
        "additional_months": own_months(rules, headcount),
        "fourteenth_hours": rules.fourteenth_hours,
        "accrual_rule": rules.accrual_rule,
        "holiday_bonus": rules.holiday_bonus,
        "home_work": rules.home_work,
        "hardship": rules.hardship,
    }
    seniority = (
        {
            "seniority_increments": parameters.seniority_increments.model_copy(
                update={"on_promotion": rules.seniority_on_promotion}
            )
        }
        if rules.seniority_on_promotion is not None
        and parameters.seniority_increments is not None
        else {}
    )
    return {
        **{k: v for k, v in own.items() if v is not None},
        **seniority,
        **ratei_update(
            rules.accrual_rule or parameters.accrual_rule, rules.accrual_by_hour
        ),
    }


def _own_insured(rules: SubsectorRules) -> dict[str, object]:
    """Return the treatment of the insured absences the sub-sector sets.

    Returns:
        The injury and the maternity rules, those set alone.
    """
    own: dict[str, object] = {}
    if rules.injury_rules is not None:
        own |= {"injury": rules.injury_rules, "legacy_section_injury": None}
    if rules.maternity is not None:
        own["maternity"] = rules.maternity
    return own


def _own_sickness(work: CCNLWorkRules, rules: SubsectorRules) -> SicknessRules | None:
    """Return the sickness rules the sub-sector sets.

    Returns:
        Its own rules, or those of the CCNL with the short-absence deductions
        of the sub-sector alone; ``None`` when it sets neither.
    """
    short = rules.short_absence_deductions
    sick = rules.sickness_rules or work.sickness_rules
    if short is None or sick is None:
        return rules.sickness_rules
    return sick.model_copy(update={"short_absence_deductions": short})


def own_work_rules(
    work: CCNLWorkRules, rules: SubsectorRules, category: WorkerCategory | None
) -> CCNLWorkRules:
    """Return the work rules with those the sub-sector sets in their place.

    Returns:
        ``work`` with the sickness, injury, maternity, Sunday-holiday, trasferta,
        time-supplement, notice, standby, crew and monthly-ratei rules that
        are set, the TFR rule, the caps of the fines, the absence rules of
        ``category`` and the leave rules: a sub-sector with ``leave_rules`` has
        those and its own by category alone, whatever the level.
    """
    absence = rules.absence_rules_by_category.get(category) if category else None
    leave = rules.leave_rules or work.leave_rules
    flex = rules.leave_flexibility
    if flex is not None and leave is not None:
        leave = leave.model_copy(update={"flexibility": flex})
    leave = hourly_leave(leave, rules.accrual_by_hour)
    own = {
        "sickness_rules": _own_sickness(work, rules),
        "sickness_rules_by_category": rules.sickness_rules_by_category or None,
        "apprentice_sickness_rules_by_category": (
            rules.apprentice_sickness_rules_by_category or None
        ),
        "injury_rules_by_category": rules.injury_rules_by_category or None,
        "sunday_holidays": rules.sunday_holidays,
        "travel_allowance": rules.travel_allowance,
        "time_supplements": rules.time_supplements,
        "notice": rules.notice,
        "standby_rules": rules.standby_rules,
        "crew_cover": rules.crew_cover,
        "monthly_extra_months": rules.monthly_extra_months,
        "commission_pay": rules.commission_pay,
        "commission_guarantee": rules.commission_guarantee,
        "absence_rules": absence,
        "absence_rules_by_category": {} if absence else None,
        "leave_rules": leave,
        "supplement_tfr": rules.supplement_tfr,
        "fine_caps": rules.fine_caps or None,
    }
    update: dict[str, object] = {k: v for k, v in own.items() if v is not None}
    if rules.leave_rules is not None:
        update |= {
            "leave_rules_by_level": {},
            "leave_rules_by_category": rules.leave_rules_by_category,
        }
    if rules.sickness_rules is not None:
        update["legacy_section_sickness_rules"] = None
    insured = _own_insured(rules)
    if insured and work.insured_absence is not None:
        update["insured_absence"] = work.insured_absence.model_copy(update=insured)
    return work.model_copy(update=update)
