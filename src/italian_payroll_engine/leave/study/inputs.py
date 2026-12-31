"""Hours of a paid study permit, as the caller states them."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.study.models import StudyPermitKind
from italian_payroll_engine.validators import (
    parse_enum,
    require_date,
    require_decimal,
    require_int,
)

if TYPE_CHECKING:
    from datetime import date

__all__ = ["StudyPermitEvent"]

_FEATURE = "leave"
_OWNER = "StudyPermitEvent"


@dataclass(frozen=True, slots=True)
class StudyPermitEvent:
    """Hours of a paid study permit taken in the month.

    The monthly pay already holds the hours, so the event adds no pay and
    deducts none: it checks them against the hours the CCNL grants, in
    proportion for a part-time worker when the CCNL says so.  The caller
    answers for the other conditions (the certificates, the end of the
    probation, the pool of hours of the workplace).

    Attributes:
        event_date: First day of the permit, within the period.
        kind: What the permit is for.
        hours: Hours of permit taken in the month, above 0.
        hours_taken_before: Hours of the same kind taken earlier in the
            period the CCNL grants them for: the calendar year for the exams,
            the three years, from 1 October 1976, for the right to study
            (Commercio). Leave at zero for a day-based exam or selection.
        days_taken_before: Earlier days in the current calendar year for
            ``EXAM_SELECTION``, including days carried in from a term that
            the agreement counts. Each such event is one certified full day.
            ``None`` for hourly permits.

    Raises:
        InvalidInputError: When a field is not of its type or out of range.
    """

    event_date: date
    kind: StudyPermitKind
    hours: Decimal
    hours_taken_before: Decimal = Decimal(0)
    days_taken_before: int | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, f"{_OWNER}.event_date", feature=_FEATURE)
        kind = parse_enum(
            self.kind, StudyPermitKind, f"{_OWNER}.kind", feature=_FEATURE
        )
        object.__setattr__(self, "kind", kind)
        require_decimal(self.hours, f"{_OWNER}.hours", feature=_FEATURE, positive=True)
        require_decimal(
            self.hours_taken_before,
            f"{_OWNER}.hours_taken_before",
            feature=_FEATURE,
            minimum=Decimal(0),
        )
        field = f"{_OWNER}.days_taken_before"
        if kind is StudyPermitKind.EXAM_SELECTION:
            require_int(
                self.days_taken_before,
                field,
                feature=_FEATURE,
                minimum=0,
                optional=True,
            )
            if self.hours_taken_before:
                msg = "State prior exam permits in days, not hours"
                raise InvalidInputError(
                    msg, field=f"{_OWNER}.hours_taken_before", feature=_FEATURE
                )
        elif self.days_taken_before is not None:
            msg = "Prior permit days apply only to exam and selection days"
            raise InvalidInputError(msg, field=field, feature=_FEATURE)
