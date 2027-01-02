"""Pay items of the end of the employment: the TFR and what is beside it."""

from __future__ import annotations

from typing import Literal

from italian_payroll_engine.pay_item.base.models import PayItemBase

__all__ = [
    "DeathMonthBalanceItem",
    "OwnershipChangeItem",
    "ResignationIndemnityItem",
    "TfrAccrualItem",
    "TfrAdvanceItem",
    "TfrSettlementItem",
]


class DeathMonthBalanceItem(PayItemBase):
    """Sum payable to survivors in addition to the worker's accrued wages."""

    kind: Literal["death_month_balance_item"] = "death_month_balance_item"


class ResignationIndemnityItem(PayItemBase):
    """Additional end-of-employment payment on a resignation for just cause."""

    kind: Literal["resignation_indemnity_item"] = "resignation_indemnity_item"


class OwnershipChangeItem(PayItemBase):
    """What who leaves without notice after a change of ownership is paid."""

    kind: Literal["ownership_change_indemnity_item"] = "ownership_change_indemnity_item"


class TfrAccrualItem(PayItemBase):
    """TFR accrual for the period (quota TFR maturata)."""

    kind: Literal["tfr_accrual_item"] = "tfr_accrual_item"


class TfrSettlementItem(PayItemBase):
    """TFR settlement on contract end (liquidazione TFR)."""

    kind: Literal["tfr_settlement_item"] = "tfr_settlement_item"


class TfrAdvanceItem(PayItemBase):
    """TFR paid in advance during the employment (anticipazione del TFR)."""

    kind: Literal["tfr_advance_item"] = "tfr_advance_item"
