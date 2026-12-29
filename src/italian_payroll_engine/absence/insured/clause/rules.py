"""The insured-absence clauses of a run, by employer section and category."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.sunday_holiday.absence.rules import (
    worked_sundays,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.employer.inputs import EmployerProfile
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["injury_by_category", "injury_sundays", "of_section"]


def of_section(
    rules: InsuredAbsenceRules | None, employer: EmployerProfile
) -> InsuredAbsenceRules | None:
    """Return ``rules`` with the injury rules of the employer's section.

    Returns:
        ``rules`` with ``legacy_section_injury`` in place of ``injury`` for an
        employer of the legacy section, when the CCNL sets them apart.
    """
    if (
        rules is None
        or rules.legacy_section_injury is None
        or not employer.legacy_section_applicable
    ):
        return rules
    return rules.model_copy(update={"injury": rules.legacy_section_injury})


def injury_sundays(
    ctx: RunContext, rules: InsuredAbsenceRules | None
) -> frozenset[date]:
    """Return the holidays on a Sunday the injury clause of ``rules`` pays.

    Returns:
        Those of :func:`worked_sundays`, none without an injury clause.
    """
    if rules is None or rules.injury is None:
        return frozenset()
    return worked_sundays(ctx, rules.injury.holiday)


def injury_by_category(work: CCNLWorkRules | None) -> bool:
    """Return whether the CCNL pays a work injury by category.

    Returns:
        ``True`` when it has ``injury_rules_by_category``.
    """
    return work is not None and bool(work.injury_rules_by_category)
