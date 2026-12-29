"""The monthly allowances a CCNL pays for tasks measured on a building.

An agreement can pay, beside the salary, a monthly amount for each task
entrusted to the worker, measured on the building it serves: so much for
each lift, for each flat, for every fifty square metres of yard (Portieri
art. 115, Tables A to A-quater).  The caller states the units of each task
(``Employment.assigned_tasks``); the agreement holds the prices here.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_DOWN, Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["TaskAllowance", "TaskAllowances", "TaskPrice"]

_ZERO, _ONE = Decimal(0), Decimal(1)


class TaskPrice(BaseModel):
    """What a task pays a month at some levels.

    Attributes:
        levels: Levels the price is of.
        each: Amount of each unit counted, or of each beyond ``totals``.
        totals: Whole amount for one unit, two units...: a table by number
            (EUR 3.13 for one lift, 4.38 for two).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: frozenset[str] = Field(min_length=1)
    each: Decimal = Field(default=_ZERO, ge=0)
    totals: tuple[Decimal, ...] = ()

    def amount(self, count: Decimal) -> Decimal:
        """Return the amount of ``count`` units.

        Returns:
            The total of the table for the count, with ``each`` for the units
            beyond it; not rounded.
        """
        listed = min(int(count), len(self.totals))
        total = self.totals[listed - 1] if listed else _ZERO
        return total + self.each * (count - listed)


class TaskAllowance(BaseModel):
    """The allowance of one task.

    Attributes:
        code: Code the caller names in ``Employment.assigned_tasks``.
        description: Name and article of the task.
        prices: Prices by level; a level without one is not paid the task.
        free: Units the salary already covers (50 rooms).
        above: Size the building must exceed for the task to be paid, then on
            all its units ("per superfici superiori a mq. 300").
        step: Units one price is for (10 rooms); a fraction counts as a
            whole step when it is above half of it ("frazione superiore a 5").
        maximum: Most units the agreement admits (6 entrances).
        divisible: Whether part of a unit is paid in proportion (the euros
            collected); otherwise the units are whole.
        group: Tasks of one group exclude each other.
        full_time_default: Whether a full-time worker is owed one unit when
            the caller does not name the task; zero leaves it out.
        extra_months: Whether the extra months pay it.
        part_time_proportionable: Whether a part time reduces it.
        absence_relevant: Whether the days of absence reduce it.
        tfr_relevant: Whether the task enters the TFR base.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    description: str
    prices: tuple[TaskPrice, ...] = Field(min_length=1)
    free: Decimal = Field(default=_ZERO, ge=0)
    above: Decimal = Field(default=_ZERO, ge=0)
    step: Decimal = Field(default=_ONE, gt=0)
    maximum: Decimal | None = Field(default=None, gt=0)
    divisible: bool = False
    group: str | None = None
    full_time_default: bool = False
    extra_months: bool = True
    part_time_proportionable: bool = True
    absence_relevant: bool = True
    tfr_relevant: bool = True

    @model_validator(mode="after")
    def _one_price_a_level(self) -> Self:
        levels = [level for price in self.prices for level in price.levels]
        if len(set(levels)) != len(levels):
            msg = f"task {self.code}: a level has two prices"
            raise ValueError(msg)
        return self

    def price(self, level: str) -> TaskPrice | None:
        """Return the price of the task at a level.

        Returns:
            ``None`` for a level the task is not paid at.
        """
        return next((p for p in self.prices if level in p.levels), None)

    def count(self, units: Decimal) -> Decimal:
        """Return the units paid out of the ``units`` of the building.

        Returns:
            The steps beyond the free units, a fraction above half a step
            counted whole; the units as they are for a divisible task; none of
            a building not above the size the task is paid from.
        """
        if units <= self.above:
            return _ZERO
        beyond = max(units - self.free, _ZERO)
        if self.divisible:
            return beyond
        return (beyond / self.step).to_integral_value(rounding=ROUND_HALF_DOWN)


class TaskAllowances(BaseModel):
    """The task allowances of a CCNL.

    Attributes:
        valid_from: First day of the tables.
        tasks: The tasks they pay.
        provenance: Source of the tables.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    valid_from: date
    tasks: tuple[TaskAllowance, ...] = Field(min_length=1)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _distinct_codes(self) -> Self:
        codes = [task.code for task in self.tasks]
        if len(set(codes)) != len(codes):
            msg = "the codes of the tasks must be distinct"
            raise ValueError(msg)
        return self
