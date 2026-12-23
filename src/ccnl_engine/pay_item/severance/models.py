"""Pay items of the TFR: accrued, paid at the end or in advance."""

from __future__ import annotations

from typing import Literal

from ccnl_engine.pay_item.base.models import PayItemBase

__all__ = ["TfrAccrualItem", "TfrAdvanceItem", "TfrSettlementItem"]


class TfrAccrualItem(PayItemBase):
    """TFR accrual for the period (quota TFR maturata)."""

    kind: Literal["tfr_accrual_item"] = "tfr_accrual_item"


class TfrSettlementItem(PayItemBase):
    """TFR settlement on contract end (liquidazione TFR)."""

    kind: Literal["tfr_settlement_item"] = "tfr_settlement_item"


class TfrAdvanceItem(PayItemBase):
    """TFR paid in advance during the employment (anticipazione del TFR)."""

    kind: Literal["tfr_advance_item"] = "tfr_advance_item"
