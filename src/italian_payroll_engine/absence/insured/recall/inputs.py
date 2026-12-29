"""The recall of a worker to arms (L. 653/1940; Commercio art. 182).

Pass the event to every regular run whose month it touches: each run
deducts the days of its month and, for a worker the employer advances the
indemnity to, pays it back.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import require_date, require_decimal, require_int

__all__ = ["MilitaryRecallEvent"]

#: Capability of a recall to arms.
FEATURE = "military_recall"
_OWNER = "MilitaryRecallEvent"


@dataclass(frozen=True, slots=True)
class MilitaryRecallEvent:
    """A span of recall to arms (L. 653/1940 art. 1).

    Attributes:
        started_on: First day under arms.
        ended_on: Last day under arms.
        military_pay: The monthly military treatment of art. 6 c. 2 (pay,
            active-service supplement, family addition), which the
            indemnity after the first months tops up to the pay of the
            employment; ``None`` when not stated, a missing fact of a run
            past those months that advances the indemnity.
        full_pay_months_used: Months of indemnity at the whole pay the
            worker had in the year before the recall, by an earlier recall:
            art. 1 grants two "nel periodo di un anno".  ``0`` when none.

    Raises:
        InvalidInputError: When a day is not a date, the recall ends before
            it starts, ``military_pay`` is not a non-negative ``Decimal`` or
            ``full_pay_months_used`` is not an int from 0 to 2.
    """

    started_on: date
    ended_on: date
    military_pay: Decimal | None = None
    full_pay_months_used: int = 0

    def __post_init__(self) -> None:  # noqa: D105
        for name in ("started_on", "ended_on"):
            require_date(getattr(self, name), f"{_OWNER}.{name}", feature=FEATURE)
        require_decimal(
            self.military_pay,
            f"{_OWNER}.military_pay",
            feature=FEATURE,
            minimum=Decimal(0),
            optional=True,
        )
        require_int(
            self.full_pay_months_used,
            f"{_OWNER}.full_pay_months_used",
            feature=FEATURE,
            minimum=0,
            maximum=2,
        )
        if self.ended_on < self.started_on:
            msg = f"{_OWNER}.ended_on must not precede started_on"
            raise InvalidInputError(msg, field=f"{_OWNER}.ended_on", feature=FEATURE)

    @property
    def event_date(self) -> date:
        """First day of the recall."""
        return self.started_on

    def within(self, first: date, last: date) -> tuple[date, date] | None:
        """Return the days of the recall within ``first``-``last``.

        Returns:
            The first and last day in common, ``None`` when none.
        """
        start, end = max(self.started_on, first), min(self.ended_on, last)
        return None if end < start else (start, end)
