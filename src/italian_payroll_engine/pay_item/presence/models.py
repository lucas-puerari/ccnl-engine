"""Pay item of the work asked for in a night of presence."""

from __future__ import annotations

from typing import Literal

from italian_payroll_engine.pay_item.base.models import PayItemBase

__all__ = ["PresenceWorkEarning"]


class PresenceWorkEarning(PayItemBase):
    """Pay of the work asked for in a night of presence."""

    kind: Literal["presence_work_earning"] = "presence_work_earning"
