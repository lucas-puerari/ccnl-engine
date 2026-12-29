"""The TFR a fixed-term worker has on the hours beside the ordinary ones."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.validators import reject
from italian_payroll_engine.working_time.event_kinds import ShiftKind
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.fixed_term.models import FixedTermPay
    from italian_payroll_engine.compensation.models import Level

__all__ = ["non_ordinary_tfr", "overtime_tfr"]


def _second_level(rule: FixedTermPay, level: Level, day: date) -> Decimal:
    if not rule.overtime_tfr_second_level:
        return Decimal(0)
    return sum(
        (
            a.monthly.value_at(day)
            for a in level.fixed_allowances
            if (a.territorial or a.company) and a.tfr_relevant
        ),
        Decimal(0),
    )


def _hour(ccnl: CCNL, level: Level, rule: FixedTermPay, day: date) -> Decimal:
    monthly = level.base_salary.value_at(day) + _second_level(rule, level, day)
    return monthly / ccnl.parameters.hourly_divisor.value_at(day)


def overtime_tfr(
    ccnl: CCNL, level: Level, events: Iterable[object], day: date
) -> Decimal:
    """Return the TFR of the non-occasional overtime of a fixed-term worker.

    Operai agricoli, art. 58: "per le ore di lavoro non ordinario, svolto
    a titolo non occasionale, tale misura è elevata al 10 per cento del
    salario contrattuale, limitatamente alle anzidette ore".

    With ``overtime_tfr_second_level`` the salario adds the elements of a
    second-level agreement that enter the TFR (Cooperative agricole art.
    66: the minimo "e del salario integrativo").

    Returns:
        ``overtime_tfr_rate`` of the salario of those hours (the base salary
        of ``level``, and the second-level elements the rule adds, over the
        hourly divisor), 0 for a worker the pay does not cover or without
        such overtime.
    """
    rule = ccnl.parameters.fixed_term_pay
    if rule is None or rule.overtime_tfr_rate is None:
        return Decimal(0)
    if ccnl.parameters.hourly_pay != rule.hourly_pay:
        return Decimal(0)
    hours = sum(
        (e.hours for e in events if isinstance(e, OvertimeEvent) and e.non_occasional),
        Decimal(0),
    )
    hourly = _hour(ccnl, level, rule, day)
    return money(hourly * hours * rule.overtime_tfr_rate.value_at(day))


def _regular_hours(event: object) -> Decimal:
    """Return the hours of a night or a holiday that are not occasional.

    A night shift of a rota is regular unless the event says otherwise.

    Returns:
        Zero for other work, for work stated occasional or not stated, and for a
        shift whose hours are not stated; an event called regular without its
        hours is refused with an ``InvalidInputError``.
    """
    if not isinstance(event, (NightShiftEvent, HolidayWorkEvent, ShiftWorkEvent)):
        return Decimal(0)
    if isinstance(event, ShiftWorkEvent) and event.kind is not ShiftKind.NIGHT:
        return Decimal(0)
    rota = isinstance(event, ShiftWorkEvent) and event.regular is None
    if not (event.regular or rota):
        return Decimal(0)
    if event.hours is None and event.regular:
        reject(
            f"{type(event).__name__}.hours",
            "stated for regular work: its TFR has a rate of its own on the hours",
            value=None,
            feature="tfr",
        )
    return event.hours or Decimal(0)


def non_ordinary_tfr(
    ccnl: CCNL, level: Level, events: Iterable[object], day: date
) -> Decimal:
    """Return what the regular hours of a night or a holiday add to the TFR.

    Operai agricoli, art. 58: "per le ore di lavoro non ordinario, svolto a titolo
    non occasionale, tale misura è elevata al 10 per cento".  Arts. 43 and 44 set
    the night and the holiday beside the overtime.  Their ordinary hours are among
    the hours worked, whose TFR has the rate of every hour: the difference is due.

    READING: the night of a regular shift is work of the night too, not occasional
    by its nature, though it is paid 10% and not 40%.

    Returns:
        The difference of the two rates on the salario of those hours, rounded
        once; 0 for a worker the pay does not cover or a CCNL whose rate is of the
        overtime alone.
    """
    rule = ccnl.parameters.fixed_term_pay
    if (
        rule is None
        or not rule.tfr_on_nights_and_holidays
        or rule.overtime_tfr_rate is None
        or rule.tfr_rate is None
        or ccnl.parameters.hourly_pay != rule.hourly_pay
    ):
        return Decimal(0)
    hours = sum((_regular_hours(e) for e in events), Decimal(0))
    more = rule.overtime_tfr_rate.value_at(day) - rule.tfr_rate.value_at(day)
    return money(_hour(ccnl, level, rule, day) * hours * more)
