"""RunKind, the kind of a payroll run, and PeriodId, the competence month of a run."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from italian_payroll_engine.validators import parse_enum, require_int

__all__ = ["PeriodId", "RunKind", "check_year_month", "run_kind"]

_MIN_YEAR = 1970
#: The last year whose next year is still a calendar date (``date`` ends in 9999).
_MAX_YEAR = 9998
_FEATURE = "payroll_run"


class RunKind(StrEnum):
    """Classification of a payroll run.

    Members compare equal to their string values, so ``RunKind.REGULAR == "regular"``
    is ``True`` and existing comparisons with plain strings continue to work.
    """

    REGULAR = "regular"
    THIRTEENTH = "thirteenth"
    FOURTEENTH = "fourteenth"
    ADJUSTMENT = "adjustment"
    TERMINATION = "termination"

    @property
    def consumes_withholding_slot(self) -> bool:
        """Whether a run of this kind takes one IRPEF withholding slot.

        Every payslip does, except an adjustment run, which corrects a run
        already closed without opening a new withholding instalment.
        """
        return self is not RunKind.ADJUSTMENT

    @property
    def rank_in_month(self) -> int:
        """Position of a run of this kind among the runs of its month.

        The regular payslip comes first, the extra months follow it
        (:meth:`~italian_payroll_engine.calendar.schedule.models.PayrollSchedule\
.from_calendar`), a termination run closes the month.  An adjustment run
        corrects a run already closed and is not ordered.
        """
        return _RANK_IN_MONTH[self]

    @property
    def repeats_in_month(self) -> bool:
        """Whether a month can hold several runs of this kind.

        Only an adjustment run can: each corrects a run already closed, so
        a second correction of the same month is a new run with the next
        sequence number.  Every other kind closes once.
        """
        return self is RunKind.ADJUSTMENT


_RANK_IN_MONTH: dict[RunKind, int] = {
    RunKind.REGULAR: 0,
    RunKind.THIRTEENTH: 1,
    RunKind.FOURTEENTH: 1,
    RunKind.TERMINATION: 2,
    RunKind.ADJUSTMENT: 3,
}


def check_year_month(owner: str, year: object, month: object) -> None:
    """Reject a month outside 1-12 or a year outside 1970-9998."""
    require_int(month, f"{owner}.month", feature=_FEATURE, minimum=1, maximum=12)
    require_int(
        year, f"{owner}.year", feature=_FEATURE, minimum=_MIN_YEAR, maximum=_MAX_YEAR
    )


def run_kind(value: object, path: str) -> RunKind:
    """Return ``value`` as a :class:`RunKind`.

    Returns:
        The run kind named by ``value``.
    """
    return parse_enum(value, RunKind, path, feature=_FEATURE)


@dataclass(frozen=True)
class PeriodId:
    """Identifies a single payroll period by calendar year and month.

    Use this instead of relying on ``structural.employment.as_of`` to
    identify the competence period.  Both the period calculation request and
    :class:`~italian_payroll_engine.period.results.PeriodResult` carry a
    ``period_id`` so consumers can match requests to results without parsing
    dates.

    Attributes:
        year: Calendar year (e.g. ``2026``).
        month: Month of competence, 1-12.
    """

    year: int
    month: int

    def __post_init__(self) -> None:
        """Validate year and month ranges.

        A ``month`` outside 1-12 or a ``year`` below 1 raises
        :class:`~italian_payroll_engine.errors.InvalidInputError`.
        """
        require_int(
            self.month, "PeriodId.month", feature="payroll_run", minimum=1, maximum=12
        )
        require_int(self.year, "PeriodId.year", feature="payroll_run", minimum=1)
