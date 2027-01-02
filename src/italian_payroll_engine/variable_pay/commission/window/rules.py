"""Which stated average of the commissions each institute reads.

A stated amount no clause of the CCNL reads is refused, never ignored.
"""

from __future__ import annotations

from dataclasses import fields
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.inputs import BonusEvent

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.variable_pay.commission.models import CommissionLevels

__all__ = [
    "Window",
    "check_commission",
    "commission_worker",
    "field_of",
    "has_annual_floor",
    "month_commissions",
    "notice_only_average",
    "reads_average_only",
    "role_leave_average",
    "suspension_average",
    "window_amount",
]

_ZERO = Decimal(0)
_AVERAGE = "twelve_month_average"
_FEATURE = "sales_commission"


class Window(StrEnum):
    """An institute, valued as the field of the facts it reads."""

    THIRTEENTH = "year_average"
    FOURTEENTH = "fourteenth"
    LEAVE = "leave_amount"
    NOTICE = "notice_average"
    OVERTIME = "half_year_average"
    OTHER = _AVERAGE


#: What the yearly average with a floor pays: the extra months and the ferie.
_FLOOR_WINDOWS = frozenset({Window.THIRTEENTH, Window.FOURTEENTH, Window.LEAVE})


def reads_average_only(ccnl: CCNL, level_code: str) -> bool:
    """Return whether every institute of the level reads the yearly average.

    Returns:
        ``True`` for a level of ``CommissionPay.average_levels``.
    """
    rules = ccnl.work_rules
    pay = None if rules is None else rules.commission_pay
    return pay is not None and level_code in pay.average_levels


def month_commissions(request: PeriodCalculationRequest) -> Decimal:
    """Return the commissions of the month the events of the run state.

    Returns:
        The sum of the ``BonusEvent`` of kind ``commission``.
    """
    return sum(
        (
            event.amount
            for event in request.events
            if isinstance(event, BonusEvent) and event.kind == "commission"
        ),
        _ZERO,
    )


def commission_worker(ccnl: CCNL, request: PeriodCalculationRequest) -> bool:
    """Return whether the institutes of the worker hold commissions.

    Returns:
        ``True`` under a CCNL with ``commission_pay``, for a level that reads
        the average only, a run that states ``PeriodFacts.commission`` or a
        month with commissions.
    """
    rules = ccnl.work_rules
    if rules is None or rules.commission_pay is None:
        return False
    return (
        reads_average_only(ccnl, request.level_code)
        or request.commission is not None
        or month_commissions(request) > 0
    )


def _levels(ccnl: CCNL, request: PeriodCalculationRequest) -> CommissionLevels | None:
    """Return the clause on the levels paid by commission the worker is of.

    Returns:
        ``None`` at another level or without the role the clause names.
    """
    rules = ccnl.work_rules
    levels = None if rules is None else rules.commission_levels
    if levels is None or request.level_code not in levels.levels:
        return None
    if levels.role is not None and levels.role not in (request.roles or frozenset()):
        return None
    return levels


def _by_role(ccnl: CCNL, request: PeriodCalculationRequest, window: Window) -> bool:
    """Return whether ``commission_levels`` gives the window to the worker.

    Returns:
        ``True`` for an extra month or the ferie the CCNL names, at a level
        and in a role paid by commission.
    """
    levels = _levels(ccnl, request)
    return levels is not None and window.name.lower() in levels.runs


def suspension_average(ccnl: CCNL, request: PeriodCalculationRequest) -> Decimal | None:
    """Return the commissions the TFR of a suspension of art. 2110 c.c. holds.

    Art. 2120 c. 3 c.c. takes the pay of the normal work, whatever the CCNL pays
    in the absence (Alimentaristi cooperative art. 57: "provvigioni [...] di
    carattere non occasionale per VV.PP.", "anche nei casi delle assenze dal lavoro
    previste dal 3° comma dell'art. 2120 C.C.").

    Returns:
        The stated monthly average, ``None`` when it is not stated, zero for a
        worker not paid by commission.
    """
    if not commission_worker(ccnl, request) and _levels(ccnl, request) is None:
        return _ZERO
    facts = request.commission
    return None if facts is None else facts.twelve_month_average


def has_annual_floor(ccnl: CCNL, request: PeriodCalculationRequest) -> bool:
    """Whether the yearly average of the worker has the floor of its level.

    Returns:
        True for a role the guarantee of the CCNL names.
    """
    rules = ccnl.work_rules
    guarantee = None if rules is None else rules.commission_guarantee
    role = None if guarantee is None else guarantee.annual_floor_role
    return role is not None and role in (request.roles or frozenset())


def field_of(
    ccnl: CCNL, request: PeriodCalculationRequest, window: Window
) -> str | None:
    """Return the field of the facts the institute of the worker reads.

    Returns:
        The name of a field of ``CommissionFacts``, ``None`` when the
        institute holds no commissions.
    """
    if window in _FLOOR_WINDOWS and has_annual_floor(ccnl, request):
        return "year_average"
    if commission_worker(ccnl, request):
        own = window not in {Window.FOURTEENTH, Window.OTHER}
        return (
            window.value
            if own and not reads_average_only(ccnl, request.level_code)
            else _AVERAGE
        )
    if window is Window.NOTICE and _notice_clause(ccnl):
        return window.value
    return _AVERAGE if _by_role(ccnl, request, window) else None


def _notice_clause(ccnl: CCNL) -> bool:
    """Return whether the notice of the CCNL holds an average of its own.

    Returns:
        ``True`` with the clause ``notice_variable_average``.
    """
    rules = ccnl.work_rules
    return rules is not None and rules.notice_variable_average is not None


def notice_only_average(
    ccnl: CCNL, request: PeriodCalculationRequest
) -> Decimal | None:
    """Return the average variable pay that only the notice indemnity holds.

    Returns:
        The stated average, ``None`` when it is not stated; zero without the
        clause, and for a worker paid by commission, whose extra months hold
        the commissions too.
    """
    if commission_worker(ccnl, request) or not _notice_clause(ccnl):
        return _ZERO
    return window_amount(ccnl, request, Window.NOTICE)


def window_amount(
    ccnl: CCNL, request: PeriodCalculationRequest, window: Window
) -> Decimal | None:
    """Return the amount of commissions the institute of the worker holds.

    Returns:
        The stated amount, ``None`` when it is needed and not stated, zero
        when the institute holds no commissions.
    """
    name = field_of(ccnl, request, window)
    if name is None:
        return _ZERO
    facts = request.commission
    value: Decimal | None = None if facts is None else getattr(facts, name)
    return value


def role_leave_average(ccnl: CCNL, request: PeriodCalculationRequest) -> Decimal:
    """Return the monthly average the ferie of a role of ``commission_levels`` hold.

    Returns:
        The stated average, zero when not stated or for any other worker.
    """
    if commission_worker(ccnl, request):
        return _ZERO
    return window_amount(ccnl, request, Window.LEAVE) or _ZERO


def check_commission(ccnl: CCNL, request: PeriodCalculationRequest) -> None:
    """Refuse the stated averages that no clause of the CCNL reads.

    The fixed part is checked with the minimum it is compared to.

    Raises:
        InvalidInputError: Naming the field.
    """
    facts = request.commission
    if facts is None:
        return
    level = request.level_code
    read = _read_commission_fields(ccnl, request)
    for field in fields(facts):
        if field.name in read or field.name == "fixed_part":
            continue
        if getattr(facts, field.name) is not None:
            msg = (
                f"no clause of {ccnl.meta.ccnl_id} reads "
                f"CommissionFacts.{field.name} for a worker of level {level}"
            )
            raise InvalidInputError(
                msg, field=f"CommissionFacts.{field.name}", feature=_FEATURE
            )


def _read_commission_fields(ccnl: CCNL, request: PeriodCalculationRequest) -> set[str]:
    """Find the averages and supplements that a worker's clauses read.

    Returns:
        Names of permitted fields on the commission facts.
    """
    level = request.level_code
    facts = request.commission
    if facts is None:
        return set()
    if commission_worker(ccnl, request):
        read = {f.name for f in fields(facts)}
        if reads_average_only(ccnl, level):
            read = {_AVERAGE}
    else:
        extra = (Window.THIRTEENTH, Window.FOURTEENTH, Window.LEAVE)
        read = {_AVERAGE} if any(_by_role(ccnl, request, w) for w in extra) else set()
        if _notice_clause(ccnl):
            read.add(Window.NOTICE.value)
    if has_annual_floor(ccnl, request):
        read.add("year_average")
    own = _levels(ccnl, request)
    if own is not None and own.flat_mission_share is not None:
        read.add("flat_mission_monthly")
    return read
