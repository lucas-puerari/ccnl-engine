"""Contractual allowances paid for counted days of actual presence."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.allowance.duration.rules import DutyIncrease
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class DailyPresenceAllowance(BaseModel):
    """A daily cash rate selected by worker facts, not by monthly proration.

    ``role`` requires a stated worker role; ``excluded_role`` disqualifies a
    worker holding it, or holding any role in the exclusion list. The role
    codes are supplied by the agreement.
    ``day_kind`` selects days at work, at the work site, or days the caller
    counts under a contractual rule that may include absences; ``declared``
    reads the days, fractions included, stated for this allowance code;
    ``ferie`` pays the days of ``ferie_from`` alone (Autoferrotranvieri, 10
    May 2022 art. 4: "esclusivamente nelle giornate di ferie"), which the
    run reads from its events, and asks for no count.
    ``exclusive_group`` prevents simultaneously paying incompatible brackets.
    ``ferie_from`` also pays the rate on each working day of ferie taken
    from that date (Assaeroporti G24 c. 4: from 1 July 2025 the allowance
    "concorre alla determinazione della retribuzione dei giorni di ferie").
    Daily earnings have no additional-month payment and are not scaled by
    the worker's part-time fraction: the count already reflects attendance.
    ``tabellare_divisors`` makes ``rate`` a share of the daily tabellare,
    the full-time monthly tabellare of the level over the divisor of the
    worker's full-time week days (Multiservizi art. 24: "15% della
    retribuzione tabellare" a day; art. 19: the monthly pay "per 22 [...]
    5 giorni settimanali e per 26 [...] 6"); an unstated week takes the
    divisor of the fewest days.
    ``uncommon_role`` marks a role few workers hold: with the roles unstated a
    run leaves the rate out with a notice, and is not blocked for the others.
    ``hired_after`` pays only the workers hired after that day (UNEBA art. 23:
    "Per gli assunti a far data dalla sottoscrizione"); an unstated hire date
    is paid.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    description: str
    rate: TimeSeries
    role: str | None = None
    excluded_role: str | tuple[str, ...] | None = None
    day_kind: Literal["work", "site", "eligible", "declared", "ferie"] = "work"
    exclusive_group: str | None = None
    tfr_relevant: bool = True
    ferie_from: date | None = None
    tabellare_divisors: Mapping[int, int] = Field(default_factory=dict)
    uncommon_role: bool = False
    hired_after: date | None = None
    duty_increase: DutyIncrease | None = None
    duty_floor: Decimal | None = None
    daily_divisor: int = 1
    eligible_levels: frozenset[str] | None = None
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _check_divisors(self) -> Self:
        if self.daily_divisor < 1 or (
            self.duty_floor is not None and not 0 < self.duty_floor <= 1
        ):
            msg = "daily duty divisor and floor must be positive"
            raise ValueError(msg)
        if self.duty_floor is not None and (
            self.ferie_from is not None or self.tabellare_divisors
        ):
            msg = "daily duty has no ferie or tabellare divisor"
            raise ValueError(msg)
        if self.day_kind == "ferie" and self.ferie_from is None:
            msg = f"daily allowance {self.code}: paid on the ferie from no date"
            raise ValueError(msg)
        if self.tabellare_divisors and self.ferie_from is not None:
            msg = f"daily allowance {self.code}: a share of the tabellare has no ferie"
            raise ValueError(msg)
        if any(d not in {5, 6} or v < 1 for d, v in self.tabellare_divisors.items()):
            msg = f"daily allowance {self.code}: divisors of 5 or 6 week days"
            raise ValueError(msg)
        return self

    def daily_amount(
        self, as_of: date, tabellare: Decimal, week_days: int | None
    ) -> Decimal:
        """Return the amount of one day on ``as_of``.

        Returns:
            The rate, or its share of ``tabellare`` over the divisor of
            ``week_days`` (the fewest days when not stated).
        """
        rate = self.rate.value_at(as_of) / self.daily_divisor
        if not self.tabellare_divisors:
            return rate
        divisor = self.tabellare_divisors.get(
            week_days or 0, self.tabellare_divisors[min(self.tabellare_divisors)]
        )
        return Decimal(rate * tabellare / divisor)

    def open_to(self, hired_on: date | None) -> bool:
        """Return whether the hire date may give the worker the rate.

        Returns:
            ``False`` for a worker hired on ``hired_after`` or before it.
        """
        return (
            self.hired_after is None
            or hired_on is None
            or (hired_on > self.hired_after)
        )

    def applies(self, roles: frozenset[str]) -> bool:
        """Whether the stated worker facts select this allowance.

        Returns:
            True when the required role is held and the exclusion absent.
        """
        if self.role is not None and self.role not in roles:
            return False
        excluded = self.excluded_role
        if isinstance(excluded, tuple):
            return roles.isdisjoint(excluded)
        return excluded is None or excluded not in roles
