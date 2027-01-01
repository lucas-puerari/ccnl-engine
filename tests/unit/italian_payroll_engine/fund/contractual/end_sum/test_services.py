"""The sum paid at the end of a worker's short employment (Prevedi, point 3).

An employment of up to three months of a worker hired from 1 October 2025
ends with a gross sum: table A times the months for an impiegato (level 3,
10.40 a month: 31.20 for three months), table B times the ordinary hours for
an operaio (level 2, 0.060876 an hour, rounded to the euro and paid net to the
Cassa Edile: 480 hours give 29.22, 29).  An apprentice gets no sum and a notice.
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.fund.contractual.end_sum.services import EndSum

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
_ZERO = Decimal(0)


def test_the_end_sum_joins_the_inps_and_irpef_bases_only() -> None:
    """31.20 more in the INPS and IRPEF bases; the TFR base and the lists stay."""
    old_decision = cast("CalculationDecision", SimpleNamespace(name="old"))
    new_decision = cast("CalculationDecision", SimpleNamespace(name="new"))
    old_issue = cast("CalculationIssue", SimpleNamespace(name="old"))
    new_issue = cast("CalculationIssue", SimpleNamespace(name="new"))
    totals = _EventTotals(
        inps_base=Decimal(1000),
        tfr_base=Decimal(1000),
        irpef_base=Decimal(1000),
        fringe_value=_ZERO,
        fringe_inps=_ZERO,
        fringe_irpef=_ZERO,
        substitute_base=_ZERO,
        decisions=(old_decision,),
        issues=(old_issue,),
    )
    total = EndSum(
        amount=Decimal("31.20"),
        decisions=(new_decision,),
        issues=(new_issue,),
    ).added_to(totals)
    assert total.inps_base == Decimal("1031.20")
    assert total.irpef_base == Decimal("1031.20")
    assert total.tfr_base == Decimal(1000)
    assert total.decisions == (old_decision, new_decision)
    assert total.issues == (old_issue, new_issue)
