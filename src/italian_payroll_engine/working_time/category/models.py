"""Time-supplement rules of a worker whose category is not known."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.working_time.models import OvertimeBand

__all__ = ["CategoryPremiums"]


@dataclass(frozen=True)
class CategoryPremiums:
    """The premiums the worker of the run would have in one category.

    Attributes:
        category: The category.
        ccnl: The CCNL of the run with the time supplements of ``category``.
        overtime: Overtime bands of the level and roles of the worker.
        unstated_role_kinds: Work kinds a band of a role pays, when the roles
            are not stated.
    """

    category: WorkerCategory
    ccnl: CCNL
    overtime: tuple[OvertimeBand, ...] = ()
    unstated_role_kinds: frozenset[str] = frozenset()
