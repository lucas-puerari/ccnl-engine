"""The notice of an apprentice whose valuation is not stated.

Lavanderie industriali art. 45 (renewal of 19 May 2026): to A2 the first
period lasts 20 months, and who is found fit passes "al termine di 12 mesi".
Between the two months the pay depends on the outcome, which only the
employer knows: the run pays the whole first period and names both amounts.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.apprenticeship.period.rules import period_index
from italian_payroll_engine.apprenticeship.rules import _apprentice_chain
from italian_payroll_engine.apprenticeship.selection.rules import select_track
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["VALUATION_FACT", "valuation_issue"]

VALUATION_FACT = "valuation_passed"


def valuation_issue(ctx: RunContext) -> CalculationIssue | None:
    """Name the unstated valuation in the months its outcome changes the pay.

    Returns:
        A non-blocking notice with the monthly pay of both outcomes, full
        time and without increments; ``None`` for any other contract, a
        stated valuation, a track without one and the months it leaves alone.
    """
    contract = ctx.request.contract_type
    if (
        not isinstance(contract, Apprentice)
        or contract.programme is not ApprenticeshipProgramme.PROFESSIONALISING
        or contract.valuation_passed is not None
    ):
        return None
    ccnl, level = ctx.contract.ccnl, ctx.contract.level
    category = ctx.request.category
    track = select_track(ccnl, level, contract, category)
    months = getattr(track, "valuation_months", None)
    if months is None:
        return None
    passed = replace(contract, valuation_passed=True)
    if period_index(ccnl, track, contract) == period_index(ccnl, track, passed):
        return None

    def pay(apprentice: Apprentice) -> tuple[str | None, Decimal]:
        chain, _, code = _apprentice_chain(
            ccnl,
            level,
            apprentice,
            0,
            ctx.request.held_roles,
            ctx.contract.tctx.competence,
            worker_category=category,
        )
        return code, chain.base + chain.allowances_total

    (low_level, low), (high_level, high) = pay(contract), pay(passed)
    return CalculationIssue(
        code="apprentice_valuation_unknown",
        capability="base_salary",
        message=(
            f"an apprentice for level {level.code} found fit passes to level "
            f"{high_level} after {months} months, {high} a month full time; the "
            "outcome of the valuation is not stated, and the amounts shown pay "
            f"level {low_level}, {low} a month: state Apprentice.valuation_passed"
        ),
        status=CalculationStatus.PROVISIONAL,
        source=None if track.provenance is None else track.provenance.location,
        fact=VALUATION_FACT,
        blocks=False,
    )
