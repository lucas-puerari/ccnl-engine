"""Put a bonus or the piecework profit in or out of the TFR base.

What the caller states of the agreement comes first
(:attr:`~italian_payroll_engine.variable_pay.inputs.BonusEvent.tfr_relevant`), then the
CCNL, for the productivity bonus of a second-level agreement, then the policy
of the pay item.  The piecework profit is in unless the CCNL leaves it out.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.working_time.tfr.models import SupplementTfr

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL
    from italian_payroll_engine.variable_pay.inputs import BonusEvent

__all__ = ["BONUS_TFR_UNSTATED", "bonus_tfr", "piecework_in_tfr"]

#: Notice of a productivity bonus in the TFR base by the CCNL alone.
BONUS_TFR_UNSTATED = CalculationIssue(
    code="second_level_bonus_tfr_unstated",
    message=(
        "the productivity bonus is in the TFR base, as the CCNL says unless the "
        "second-level agreement leaves it out: state BonusEvent.tfr_relevant"
    ),
    status=CalculationStatus.FINAL,
    capability="tfr",
    cause=IssueCause.CONDITION,
    blocks=False,
)


def bonus_tfr(
    ccnl: CCNL | None, event: BonusEvent, amount: Decimal, policy: Decimal
) -> tuple[Decimal, tuple[CalculationIssue, ...]]:
    """Return the part of the bonus ``amount`` in the TFR base.

    Args:
        ccnl: The CCNL of the run.
        event: The bonus.
        amount: Its pay.
        policy: What the policy of the pay item puts in the base.

    Returns:
        The amount in the base, with a notice when the CCNL puts it in and
        the event does not say whether the agreement leaves it out; nothing
        when the list of the CCNL has no such bonus.
    """
    if event.tfr_relevant is not None:
        return (amount if event.tfr_relevant else Decimal(0)), ()
    work = None if ccnl is None else ccnl.work_rules
    rule = None if work is None else work.supplement_tfr
    if event.kind != "productivity_bonus" or rule is None:
        return policy, ()
    if rule.second_level_bonus is SupplementTfr.EXCLUDED:
        return Decimal(0), ()
    if rule.second_level_bonus is SupplementTfr.INCLUDED:
        return amount, (BONUS_TFR_UNSTATED,)
    return policy, ()


def piecework_in_tfr(ccnl: CCNL | None) -> bool:
    """Return whether the piecework profit is in the TFR base of ``ccnl``.

    Returns:
        ``False`` when its rule leaves it out (``SupplementTfrRule.piecework``).
    """
    work = None if ccnl is None else ccnl.work_rules
    rule = None if work is None else work.supplement_tfr
    return rule is None or rule.piecework is not SupplementTfr.EXCLUDED
