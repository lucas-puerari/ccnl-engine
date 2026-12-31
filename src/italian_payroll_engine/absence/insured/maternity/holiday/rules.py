"""Holiday top-up during compulsory maternity, net of already paid shares."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.compensation.proration.rules import SUNDAY
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import MonthPay


class MaternityHoliday(BaseModel):
    """Daily pay target for a holiday during maternity leave.

    Attributes:
        rate: Share of the daily pay the holiday reaches, INPS included.
        excluded_days: Codes of the national calendar (``MM-DD``) the clause
            does not cover, e.g. ``10-04``, a holiday from 2026.
        added_days: Days (``MM-DD``) the clause names that are no national
            holiday (Pulizia artigianato art. 45: "4 novembre").
        includes_patron_saint: Whether the employer's local patron saint day
            belongs to the holiday target when the employer states its date.
        includes_sundays: Whether a holiday on a Sunday is topped up too, to
            one daily quota (Studi art. 110 c. 8: "le festività"); in the
            optional leave too (CED art. 157: "le festività cadenti nel
            periodo di assenza obbligatoria e facoltativa").
        categories: Categories the clause covers, every one when empty (Terme
            art. 30 III: "la retribuzione normale che l'operaio avrebbe
            percepito").  Only the target of the compulsory leave has them.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    excluded_days: tuple[str, ...] = ()
    added_days: tuple[str, ...] = ()
    includes_patron_saint: bool = False
    includes_sundays: bool = False
    categories: tuple[WorkerCategory, ...] = ()
    provenance: RuleProvenance

    def holidays(
        self, first: date, last: date, patron_saint_day: str | None = None
    ) -> frozenset[date]:
        """Return the covered holidays from ``first`` to ``last``.

        Returns:
            Their dates, the excluded national codes left out, plus the days
            the clause adds and the stated local patron saint day when it
            includes it.
        """
        calendar = load_national_holidays()
        kept = tuple(h for h in calendar.holidays if h.day not in self.excluded_days)
        days = set(calendar.model_copy(update={"holidays": kept}).between(first, last))
        local = (patron_saint_day,) if self.includes_patron_saint else ()
        for code in filter(None, (*self.added_days, *local)):
            month, day = (int(part) for part in code.split("-"))
            for year in range(first.year, last.year + 1):
                try:
                    named = date(year, month, day)
                except ValueError:  # 29 February in a non-leap year
                    continue
                if first <= named <= last:
                    days.add(named)
        return frozenset(days)

    def covers(self, category: WorkerCategory | None) -> bool | None:
        """Return whether the clause covers a worker of ``category``.

        Returns:
            ``None`` when it goes by a category that is not known.
        """
        if not self.categories:
            return True
        return None if category is None else category in self.categories


def holiday_top_up(
    rate: Decimal,
    holidays: frozenset[date],
    first: date,
    last: date,
    pay: MonthPay,
    inps_daily: Decimal,
    integration: Decimal,
    covered: int,
    covered_end: date,
    *,
    sundays: bool = False,
) -> Decimal:
    """Return additional holiday pay after allocating monthly integration.

    Returns:
        The employer share still due on the covered weekday holidays, and on
        the Sunday ones when ``sundays``: a Sunday, with no payable day of its
        own, is worth one daily quota of the monthly pay.
    """
    covered_pay = integration / Decimal(covered) if covered else Decimal(0)
    extra = Decimal(0)
    for day in holidays:
        if first <= day <= last and (sundays or day.weekday() != SUNDAY):
            paid = covered_pay if day <= covered_end else Decimal(0)
            daily_pay = holiday_quota(pay, day)
            extra += money(max(rate * daily_pay - inps_daily - paid, Decimal(0)))
    return extra


def holiday_quota(pay: MonthPay, day: date) -> Decimal:
    """Return the pay of the holiday ``day`` of a leave.

    Returns:
        What the day deducts; one daily quota on a Sunday and on the weekly
        rest, which have no payable day of their own.
    """
    if day.weekday() in {SUNDAY, pay.quota.rest_day}:
        return day_quota(pay)
    return pay.deducted(day, day)[1]


def day_quota(pay: MonthPay) -> Decimal:
    """Return one daily quota of the monthly pay: the pay over its divisor.

    Returns:
        The base, seniority and absence elements of one payable day.
    """
    part = pay.chain.prorated(pay.quota.daily_hours or Decimal(1), pay.quota.divisor)
    return part.base + part.seniority + part.absence_total
