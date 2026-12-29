"""What the employer entrusts to the worker beside the duties of the level.

The facts the employment and the request of a run have in common: both
inherit them, by name, so a new one is stated here once.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal

from italian_payroll_engine.compensation.task.inputs import frozen_tasks
from italian_payroll_engine.employment.duties.inputs import (
    HigherDuties,
    check_higher_duties,
)
from italian_payroll_engine.employment.lodging.inputs import ServiceLodging

__all__ = ["EntrustedWork"]


@dataclass(frozen=True, kw_only=True)
class EntrustedWork:
    """Higher duties, tasks and lodging entrusted to the worker.

    Attributes:
        higher_duties: Periods on the duties of a higher level, in date order.
        service_lodging: The employer's dwelling the worker lives in; ``None``
            unstated.
        assigned_tasks: Units of each task entrusted in the month, by the codes of
            the CCNL (Portieri art. 115).  A stated mapping is complete, but for a
            task the full-time contract includes, left out by 0.  ``None``, not
            known: that task alone is paid, with a notice.
    """

    higher_duties: tuple[HigherDuties, ...] = ()
    service_lodging: ServiceLodging | None = None
    assigned_tasks: Mapping[str, Decimal] | None = None

    def __post_init__(self) -> None:
        """Check the duties and the tasks and keep them immutable."""
        duties = check_higher_duties(self.higher_duties)
        object.__setattr__(self, "higher_duties", duties)
        object.__setattr__(self, "assigned_tasks", frozen_tasks(self.assigned_tasks))
