"""The notice of a quattordicesima that depends on the size of the firm.

Alimentari, oleario-margariniero, point 19 (PDF p. 281): "Il calcolo dei
dipendenti [...] viene effettuato al 1° gennaio di ogni anno prendendo in
considerazione i dipendenti con contratto a tempo indeterminato in forza alla
data citata".  The run reads the headcount of the employer, which counts
every employee and sets its INPS rates too: the notice says which ones the
clause counts.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["fourteenth_headcount_issue"]


def fourteenth_headcount_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a quattordicesima paid by the headcount.

    Returns:
        A notice that does not stop the payment, on a run that pays a
        quattordicesima or its ratei and for a sub-sector that grants it by
        the size of the firm; ``None`` otherwise.
    """
    work, employer = ctx.contract.ccnl.work_rules, ctx.request.employer
    rules = None if work is None else work.subsector_rules.get(employer.subsector or "")
    if rules is None or not rules.additional_months_by_headcount:
        return None
    settled = any(s.kind is ExtraMonthKind.FOURTEENTH for s in ctx.settlements)
    if ctx.run_kind is not RunKind.FOURTEENTH and not settled:
        return None
    return CalculationIssue(
        code="fourteenth_by_headcount",
        capability="base_salary",
        message=(
            "the quattordicesima follows the size of the firm, read from the "
            f"{employer.headcount.value} employees of EmployerProfile.headcount; the "
            "clause counts only the permanent ones in service on 1 January, and a "
            "firm where they fall in another band owes the share of that band"
        ),
        status=CalculationStatus.FINAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
