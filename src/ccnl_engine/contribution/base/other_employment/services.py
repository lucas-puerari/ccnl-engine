"""INPS base of the worker's other employments, when none is declared.

The IVS massimale is per worker (L. 335/1995 art. 2 c. 18; INPS circ.
237/2016 par. 3.1): the base of the other employments of the competence
year counts toward it, and toward the band of the additional 1% IVS
(D.L. 384/1992 art. 3-ter; INPS circ. 6/2026 note 10).  Whether the
base of other employers is stated is a fact
(:class:`~ccnl_engine.contribution.base.models.InpsBaseYtd`): ``0`` says
there is none, ``None`` that none was declared.

The worker shows the pay of the other employers (INPS circ. 48/2024), and
the employer who is shown nothing contributes on this employment alone.  So
does the run, with a notice whenever its INPS rules carry a massimale the
worker may be subject to or a 1% threshold.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
)

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["FACT", "other_employers_issue"]

FACT = "other_employers"
_ZERO = Decimal(0)


def other_employers_issue(
    ctx: RunContext, period_inps_base: Decimal
) -> CalculationIssue | None:
    """Return the notice of an undeclared base of other employers.

    Args:
        ctx: Context of the run.
        period_inps_base: INPS base of the run.

    Returns:
        A notice naming the base of other employments when it is not declared
        and could change the contributions of the run, else ``None``.
    """
    base = ctx.opening.accrual.inps_base(ctx.cp.year)
    inps = ctx.contract.year_rules.inps
    if base.other_employers_known or inps is None or period_inps_base <= _ZERO:
        return None
    history = ctx.request.contribution_history
    massimale = inps.ceiling is not None and (
        history is None or history.ivs_ceiling_applies
    )
    additional = inps.employee_additional is not None
    if not (massimale or additional):
        return None
    return CalculationIssue(
        code="other_employment_inps_base_undeclared",
        capability="inps_employee",
        message=(
            f"the worker declared no other employment of {ctx.cp.year}: its INPS "
            "base, which counts toward the IVS massimale (L. 335/1995 art. 2 c. "
            "18; INPS circ. 237/2016 par. 3.1) and the band of the additional 1% "
            "IVS, is taken as zero; once declared (INPS circ. 48/2024) state it "
            "in CurrentYearTaxFacts.other_employment_inps_base or in the imported "
            "OpeningBalances.inps_bases"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=FACT,
        blocks=False,
    )
