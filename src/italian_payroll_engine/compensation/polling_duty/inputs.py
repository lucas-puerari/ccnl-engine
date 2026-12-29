"""Days of electoral duty that fall on a day the worker does not work."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import require_date, require_instance

__all__ = ["FEATURE", "PollingDutyEvent"]

#: Capability of the electoral duty.
FEATURE = "polling_duty"
_OWNER = "PollingDutyEvent"


@dataclass(frozen=True, slots=True)
class PollingDutyEvent:
    """Electoral duty on rest days, non-working days or public holidays.

    Whoever serves at a polling station (chair, clerk, scrutineer, list
    representative, or representative of a party or of the promoters at a
    referendum) is absent for the whole of the operations, and the days are
    "giorni di attività lavorativa" to all effects (art. 119 D.P.R.
    361/1957).  The days the worker would have worked stay in the monthly
    pay and need no event.  For the "giorni festivi o non lavorativi" the
    worker is owed a pay on top of the monthly one, or a compensatory rest
    (art. 1 L. 69/1992): this event states those days only.

    Attributes:
        days: The days of duty on a weekly rest day, a day of the week not
            worked or a public holiday, in order, each once, in one month.
            State the days paid and the days rested in two events.
        compensatory_rest: Whether the worker rests on another working day
            instead (the month stays whole and nothing is added); ``False``
            when the days are paid.  ``None`` when not stated: the run pays
            nothing and reports the missing fact.

    Raises:
        InvalidInputError: When a field is not of its type, or the days are
            none, out of order, repeated or of more than one month.
    """

    days: tuple[date, ...]
    compensatory_rest: bool | None = None

    def __post_init__(self) -> None:  # noqa: D105
        field = f"{_OWNER}.days"
        if not isinstance(self.days, tuple) or not self.days:
            msg = f"{field} must be a tuple of at least one date"
            raise InvalidInputError(msg, field=field, feature=FEATURE)
        for day in self.days:
            require_date(day, field, feature=FEATURE)
        if list(self.days) != sorted(set(self.days)):
            msg = f"{field} must be in order, each day once"
            raise InvalidInputError(msg, field=field, feature=FEATURE)
        if len({(day.year, day.month) for day in self.days}) > 1:
            msg = f"{field} must be of one month: state one event per month"
            raise InvalidInputError(msg, field=field, feature=FEATURE)
        require_instance(
            self.compensatory_rest,
            bool,
            f"{_OWNER}.compensatory_rest",
            feature=FEATURE,
            optional=True,
        )

    @property
    def event_date(self) -> date:
        """First day of duty."""
        return self.days[0]
