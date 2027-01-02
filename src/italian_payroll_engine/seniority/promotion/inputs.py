"""The promotions of a worker, for the increments a CCNL reprices late."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from italian_payroll_engine.employment.fact.inputs import FEATURE
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import (
    require_date,
    require_instance,
    require_str,
)

__all__ = ["SeniorityPromotion"]


@dataclass(frozen=True, slots=True)
class SeniorityPromotion:
    """The last change of level of the worker, for the increments it reprices.

    Some CCNLs reprice the increments matured before a promotion at the
    amounts of the new level only when the next increment matures
    (Turismo art. 158 c. 6: "gli importi relativi agli scatti precedenti
    saranno ricalcolati in base al nuovo valore al momento di maturazione
    del nuovo scatto"); until then they keep the amount of the level they
    were matured at.  A :class:`~italian_payroll_engine.CompetenceYearPlan` derives it
    from an :class:`~italian_payroll_engine.inputs.EmploymentChange` of level; state it
    for a promotion before the plan or for a single run.

    Attributes:
        effective_on: First day of the new level.
        from_level: Level code before the change.
        earlier: The promotion that led to ``from_level``. For a clock
            restarted by nomination, omit it only if no earlier nomination
            restarted that clock, even if an increment matured in between.
            For repricing, state it when no increment matured since or when
            the CCNL keeps the earlier increments fixed.

    Raises:
        InvalidInputError: When ``effective_on`` is not a date,
            ``from_level`` is blank or ``earlier`` is not a promotion of an
            earlier day.
    """

    effective_on: date
    from_level: str
    earlier: SeniorityPromotion | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_date(
            self.effective_on, "SeniorityPromotion.effective_on", feature=FEATURE
        )
        require_str(
            self.from_level,
            "SeniorityPromotion.from_level",
            feature=FEATURE,
            non_blank=True,
        )
        require_instance(
            self.earlier,
            SeniorityPromotion,
            "SeniorityPromotion.earlier",
            feature=FEATURE,
            optional=True,
        )
        if self.earlier is not None and self.earlier.effective_on >= self.effective_on:
            msg = (
                f"the earlier promotion of {self.earlier.effective_on} is not "
                f"before the one of {self.effective_on}"
            )
            raise InvalidInputError(
                msg,
                field="SeniorityPromotion.earlier",
                feature=FEATURE,
                remediation="State the promotions from the last to the first.",
            )
