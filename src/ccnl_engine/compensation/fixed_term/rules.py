"""Take the pay a CCNL sets apart for a fixed-term worker."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.employment.fixed_term.inputs import NaspiExclusion
from ccnl_engine.employment.inputs import FixedTerm
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.validators import reject
from ccnl_engine.working_time.inputs import OvertimeEvent
from ccnl_engine.working_time.tfr.models import SupplementTfr

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from ccnl_engine.agreement.coverage.models import CCNLWorkRules
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.fixed_term.models import FixedTermPay
    from ccnl_engine.compensation.models import Level
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.leave.models import LeaveRules
    from ccnl_engine.sector.models import YearRules
    from ccnl_engine.working_time.models import TimeSupplements
    from ccnl_engine.working_time.tfr.models import SupplementTfrRule

__all__ = [
    "covers",
    "overtime_hours",
    "overtime_tfr",
    "with_fixed_term_pay",
    "with_fixed_term_tfr",
]


def covers(ccnl: CCNL, category: WorkerCategory | None, contract_type: object) -> bool:
    """Whether the CCNL pays this worker by its fixed-term pay.

    Returns:
        ``True`` for a fixed-term worker of a category of
        ``parameters.fixed_term_pay``, seasonal when the rule is
        ``seasonal_only`` and not paid as a permanent one.
    """
    rule = ccnl.parameters.fixed_term_pay
    return (
        rule is not None
        and isinstance(contract_type, FixedTerm)
        and category in rule.categories
        and not contract_type.paid_as_permanent
        and (
            not rule.seasonal_only
            or contract_type.naspi_exclusion is NaspiExclusion.SEASONAL
        )
    )


def _own_tfr(work: CCNLWorkRules, rule: FixedTermPay) -> SupplementTfrRule | None:
    """Return the rule on the overtime and the premiums in the TFR base.

    Returns:
        That of the CCNL, with both out of the base when the TFR of the
        fixed-term worker is a rate on the salario of the hours and the
        overtime has its own (operai agricoli art. 58: 8.63% and 10%).
    """
    found = work.supplement_tfr
    if found is None or rule.overtime_tfr_rate is None:
        return found
    out = SupplementTfr.EXCLUDED
    return found.model_copy(update={"overtime": out, "premiums": out})


def _own_supplements(work: CCNLWorkRules, rule: FixedTermPay) -> TimeSupplements | None:
    """Return the supplements of the hours, those of a holiday with the others.

    Returns:
        Those of the CCNL, whose bands pay no hour apart when the rule has
        the hours of a holiday in the hours worked.
    """
    found = work.time_supplements
    if found is None or not rule.holiday_hours_in_worked:
        return found
    bands = tuple(
        b.model_copy(update={"hours_paid_apart": False}) for b in found.supplement_bands
    )
    return found.model_copy(update={"supplement_bands": bands})


def _own_leave(work: CCNLWorkRules) -> LeaveRules | None:
    """Return the account of the overtime banked, the only leave of its own.

    Returns:
        The rules of the CCNL without ferie and permits, which the percentages
        stand for; ``None`` without an account of the banked hours.
    """
    found = work.leave_rules
    if found is None or found.banked_overtime is None:
        return None
    return found.model_copy(update={"ferie_accrual": None, "permits": ()})


def _check_as_permanent(rule: FixedTermPay | None, contract_type: object) -> None:
    stated = isinstance(contract_type, FixedTerm) and contract_type.paid_as_permanent
    if stated and (rule is None or rule.as_permanent is None):
        reject(
            "FixedTerm.paid_as_permanent",
            "false: no clause of the CCNL lets the employer choose it",
            value=True,
            feature="base_salary",
        )


def with_fixed_term_pay(
    ccnl: CCNL, category: WorkerCategory | None, contract_type: object
) -> CCNL:
    """Return ``ccnl`` with the pay of a fixed-term worker it sets apart.

    A fixed-term worker of a category of ``parameters.fixed_term_pay`` is
    paid by its hourly pay, with its monthly payments, accrues no ferie and
    takes no quota for a holiday on a Sunday (the percentages on the hours
    stand for the ferie and the festività: OTD art. 50, Ortofrutticoli
    artt. 55 and 72).

    Returns:
        ``ccnl`` unchanged, or a copy with the hourly pay, the monthly
        payments, the banked hours alone (:func:`_own_leave`), no Sunday-holiday
        clause, the TFR base (:func:`_own_tfr`) and the supplements
        (:func:`_own_supplements`) of the fixed-term worker.  A worker stated
        paid as a permanent one with no clause for it is refused with an
        ``InvalidInputError``.
    """
    rule = ccnl.parameters.fixed_term_pay
    _check_as_permanent(rule, contract_type)
    if rule is None or not covers(ccnl, category, contract_type):
        return ccnl
    parameters = ccnl.parameters.model_copy(
        update={
            "hourly_pay": rule.hourly_pay,
            "additional_months": rule.additional_months,
        }
    )
    work = ccnl.work_rules
    return ccnl.model_copy(
        update={
            "parameters": parameters,
            "work_rules": None
            if work is None
            else work.model_copy(
                update={
                    "leave_rules": _own_leave(work),
                    "sunday_holidays": None,
                    "supplement_tfr": _own_tfr(work, rule),
                    "time_supplements": _own_supplements(work, rule),
                }
            ),
        }
    )


def with_fixed_term_tfr(
    year_rules: YearRules,
    ccnl: CCNL,
    category: WorkerCategory | None,
    contract_type: object,
    day: date,
) -> YearRules:
    """Return ``year_rules`` with the TFR rate of a fixed-term worker.

    The quota of a worker covered by a ``tfr_rate`` is that share of the
    TFR pay: the divisor becomes its inverse.

    Returns:
        ``year_rules`` unchanged, or a copy whose TFR accrual divisor is
        one over the rate in force on ``day``.
    """
    rule = ccnl.parameters.fixed_term_pay
    if (
        rule is None
        or rule.tfr_rate is None
        or not covers(ccnl, category, contract_type)
    ):
        return year_rules
    rate = rule.tfr_rate.value_at(day)
    tfr = year_rules.tfr.model_copy(update={"accrual_divisor": 1 / rate})
    return year_rules.model_copy(update={"tfr": tfr})


def overtime_hours(ccnl: CCNL, events: Iterable[object]) -> Decimal:
    """Return the overtime hours the percentages of a fixed-term worker add.

    Operai agricoli art. 44: the terzo elemento "viene corrisposto anche per
    le ore straordinarie, festive e notturne, ma nella misura in atto per le
    ore ordinarie".  The ordinary night and holiday hours are already in
    the hours worked; the overtime hours of the run are not.

    Returns:
        The hours of the overtime events when ``ccnl`` pays the run's worker
        by its fixed-term pay (``with_fixed_term_pay`` applied), else 0.
    """
    rule = ccnl.parameters.fixed_term_pay
    if (
        rule is None
        or not rule.percentages_on_overtime
        or ccnl.parameters.hourly_pay != rule.hourly_pay
    ):
        return Decimal(0)
    return sum((e.hours for e in events if isinstance(e, OvertimeEvent)), Decimal(0))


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
    divisor = ccnl.parameters.hourly_divisor.value_at(day)
    hourly = (
        level.base_salary.value_at(day) + _second_level(rule, level, day)
    ) / divisor
    return money(hourly * hours * rule.overtime_tfr_rate.value_at(day))
