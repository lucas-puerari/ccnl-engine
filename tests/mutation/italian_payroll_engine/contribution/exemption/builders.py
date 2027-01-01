"""A stand-in for the run context the exemption functions read.

The functions of the exemptions read only a few facts of the context: the
request, the INPS rules, the competence month, the category and the run.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["exemption_context"]


def exemption_context(
    competence: date = date(2026, 1, 1),
    *,
    run_kind: RunKind = RunKind.REGULAR,
    inps: object | None = None,
    **request: object,
) -> RunContext:
    """Build a permanent private worker's context with the facts given.

    Returns:
        The context; ``request`` fields not given are unstated.
    """
    fields: dict[str, object] = {
        "contract_type": Permanent(),
        "contribution_exemption": None,
        "mothers_exemption": None,
        "employment_period": None,
        "weekly_hours": None,
        "full_time_weekly_hours": None,
        "type_b_disadvantaged": None,
        "type_b_detainee": None,
        **request,
    }
    rules = SimpleNamespace(public_funds=None) if inps is None else inps
    context = SimpleNamespace(
        request=SimpleNamespace(**fields),
        contract=SimpleNamespace(
            year_rules=SimpleNamespace(inps=rules),
            tctx=SimpleNamespace(competence=competence),
        ),
        worker_category=None,
        run_kind=run_kind,
        fiscal_year=competence.year,
    )
    return cast("RunContext", context)
