"""The percentages a sick or injury day of a worker paid by the hour earns.

A run that pays the worker by the hour pays the percentages on the hours
worked alone (:mod:`~italian_payroll_engine.compensation.hourly.services`); a sick or
injury day is not among them.  The clauses with an ``absence`` rule earn,
on each such day, the hours of a normal day at the rate of the band the
day falls in: the sickness handler passes the sick days within the
comporto, the injury handler the days of the inability, the maternity
handler those of the leave.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

from italian_payroll_engine.compensation.hourly.base.rules import (
    hour_pay,
    percentage_due,
    percentage_hourly_base,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from datetime import date

    from italian_payroll_engine.calendar.holiday.models import NationalHolidays
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.hourly.absence.models import (
        AbsenceBand,
        AbsencePercentage,
    )
    from italian_payroll_engine.compensation.hourly.models import HourlyPercentage
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "AbsenceAmount",
    "AbsenceTerms",
    "absence_amounts",
    "absence_terms",
    "contract_week",
    "span_days",
]

_ZERO = Decimal(0)
_ONE = Decimal(1)
Kind = Literal["sickness", "injury", "maternity"]


@dataclass(frozen=True)
class AbsenceAmount:
    """One band of a percentage on the absence days of an event.

    Attributes:
        percentage: The clause of the CCNL.
        clause: Its absence rule.
        band: Position of the band among the clause's bands of the kind.
        hours: Normal hours of the days of the band.
        base: Hourly base of the clause times ``hours``.
        rate: Rate of the band.
        amount: ``base`` x ``rate`` to the cent.
        net_rate: Rate accrued with the Cassa Edile, ``None`` for cash.
        accrual: ``base`` x ``net_rate`` to the cent, withheld from the pay.
    """

    percentage: HourlyPercentage
    clause: AbsencePercentage
    band: int
    hours: Decimal
    base: Decimal
    rate: Decimal
    amount: Decimal
    net_rate: Decimal | None
    accrual: Decimal


@dataclass(frozen=True)
class AbsenceTerms:
    """What a run values the absence days of a worker paid by the hour with.

    Attributes:
        percentages: The clauses in force with their absence rule.
        chain: Full-time pay chain of a month, before the hours.
        divisor: Hourly divisor of the CCNL.
        weekly_hours: Contracted weekly hours the worker states, ``None``
            for the clause's normal week.
        week_days: Working days of the week the worker states, ``None``
            for the clause's.
        holidays: National holidays, never a normal working day.
        rule: Identifier of the CCNL hourly pay rule.
        rule_version: Version of the CCNL ruleset.
        day: Competence day, of the rates of the elements paid by the hour.
        worked: Whether the run pays any hour worked: a pay period with
            none is one the conventional net of the Cassa Edile does not
            apply to (Allegato on the withholdings, point 4).
        on_trial: Sick days in a probation the CCNL pays after: only a band
            owed ``in_probation`` holds them.
        tfr_hour: What an hour of work adds to the TFR base, every percentage in.
    """

    percentages: tuple[tuple[HourlyPercentage, AbsencePercentage], ...]
    chain: MonthlyPayChain
    divisor: Decimal
    weekly_hours: Decimal | None
    week_days: int | None
    holidays: NationalHolidays
    rule: str
    rule_version: str
    day: date
    worked: bool = True
    on_trial: frozenset[date] = frozenset()
    tfr_hour: Decimal = _ZERO

    def daily_hours(self, clause: AbsencePercentage) -> Decimal:
        """Return the hours of a normal working day under ``clause``.

        Returns:
            The weekly hours over the working days of the week.
        """
        weekly = self.weekly_hours or clause.standard_weekly_hours
        return weekly / (self.week_days or clause.week_days)

    def working(self, clause: AbsencePercentage, day: date) -> bool:
        """Return whether ``day`` is a normal working day under ``clause``.

        Returns:
            Whether the day is within the working days of the week, from
            Monday, and not a national holiday.
        """
        days = self.week_days or clause.week_days
        return day.weekday() < days and day not in self.holidays.between(day, day)


def contract_week(ctx: RunContext) -> Decimal | None:
    """Return the weekly hours an absence of the worker of ``ctx`` is valued on.

    Returns:
        The hours he states, else those of his level where the CCNL sets them
        apart (:attr:`HourlyPay.weekly_hours_by_level`); ``None`` for the
        normal week of the clause.
    """
    if ctx.request.weekly_hours is not None:
        return ctx.request.weekly_hours.value
    pay = ctx.contract.ccnl.parameters.hourly_pay
    if pay is None:
        return None
    return pay.weekly_hours_by_level.get(ctx.request.level_code)


def absence_terms(ctx: RunContext) -> AbsenceTerms | None:
    """Return the terms the absence days of the run are valued with.

    Returns:
        The terms of a run paid by the hour whose CCNL keeps a percentage
        in force on the absence days; ``None`` otherwise.
    """
    ccnl = ctx.contract.ccnl
    spec = ccnl.parameters.hourly_pay
    hourly = ctx.proration.hourly
    if spec is None or hourly is None:
        return None
    day = ctx.contract.tctx.competence
    request = ctx.request
    due = tuple(
        p
        for p in spec.percentages
        if percentage_due(p, request.contract_type, day, request.roles)
    )
    percentages = tuple((p, p.absence) for p in due if p.absence is not None)
    if not percentages:
        return None
    ruleset, chain = ccnl.ruleset, ctx.full_time_chain
    divisor = ccnl.parameters.hourly_divisor.value_at(day)
    return AbsenceTerms(
        percentages=percentages,
        chain=chain,
        divisor=divisor,
        weekly_hours=contract_week(ctx),
        week_days=request.full_time_week_days,
        holidays=ctx.repo.load_national_holidays(),
        rule=f"ccnl/{ccnl.meta.ccnl_id}" if ruleset is None else ruleset.id,
        rule_version=str(day.year) if ruleset is None else ruleset.version,
        day=day,
        worked=bool(hourly.hours),
        tfr_hour=hour_pay(chain, due, divisor, day, in_tfr=True),
    )


def _band(bands: tuple[AbsenceBand, ...], index: int, length: int | None) -> int | None:
    """Return the position of the first band holding day ``index``.

    Returns:
        The position, ``None`` when no band holds the day.
    """
    return next((n for n, band in enumerate(bands) if band.holds(index, length)), None)


def _counts(
    terms: AbsenceTerms,
    clause: AbsencePercentage,
    bands: tuple[AbsenceBand, ...],
    days: tuple[tuple[date, int], ...],
    length: int | None,
    kept: Mapping[date, Decimal],
) -> list[Decimal]:
    """Return the normal working days each band holds.

    Returns:
        One count per band, in their order, a day counting for its share of
        ``kept`` and whole without one.
    """
    counts = [_ZERO] * len(bands)
    for day, index in days:
        found = _band(bands, index, length)
        if found is None or not terms.working(clause, day):
            continue
        if bands[found].in_probation or day not in terms.on_trial:
            counts[found] += kept.get(day, _ONE)
    return counts


def absence_amounts(
    terms: AbsenceTerms | None,
    kind: Kind,
    days: Iterable[tuple[date, int]],
    length: int | None,
    kept: Mapping[date, Decimal] | None = None,
) -> tuple[AbsenceAmount, ...]:
    """Return the percentages earned on the absence ``days`` of one event.

    Args:
        terms: The terms of the run, ``None`` when no percentage applies.
        kind: Whether the days are of a sickness, an injury or a maternity.
        days: Each day with its index in the absence.
        length: Days of the illness, its relapses counted; ``None``
            for another absence, which no band limits by length.
        kept: Share of a day a missed medical check leaves; a day out of it
            is whole.

    Returns:
        One amount per clause and band holding a normal working day, in
        the order of the clauses and of the bands; none without terms.
    """
    if terms is None:
        return ()
    listed = tuple(days)
    amounts: list[AbsenceAmount] = []
    for percentage, clause in terms.percentages:
        bands: tuple[AbsenceBand, ...] = getattr(clause, kind)
        hourly = percentage_hourly_base(
            terms.chain, percentage, terms.divisor, terms.day
        )
        counts = _counts(terms, clause, bands, listed, length, kept or {})
        for position, count in enumerate(counts):
            if count == 0:
                continue
            band = bands[position]
            hours = terms.daily_hours(clause) * count
            base = money(hourly * hours)
            net = band.net_rate
            amounts.append(
                AbsenceAmount(
                    percentage=percentage,
                    clause=clause,
                    band=position,
                    hours=hours,
                    base=base,
                    rate=band.rate,
                    amount=money(base * band.rate),
                    net_rate=net,
                    accrual=_ZERO if net is None else money(base * net),
                )
            )
    return tuple(amounts)


def span_days(
    first: date, last: date, start: date, offset: int
) -> tuple[tuple[date, int], ...]:
    """Return each day from ``first`` to ``last`` with its absence index.

    Returns:
        The days, the index of ``start`` being ``offset``.
    """
    return tuple(
        (first + timedelta(days=n), (first - start).days + n + offset)
        for n in range((last - first).days + 1)
    )
