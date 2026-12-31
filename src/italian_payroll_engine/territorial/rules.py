"""Pay the elements of the provincial table of the work province.

The table of the province
(:class:`~italian_payroll_engine.territorial.models.TerritorialTable`)
is rewritten into the models the pay paths already read: an hourly or
monthly allowance becomes an
:class:`~italian_payroll_engine.compensation.models.Allowance`
of the level, a daily allowance a
:class:`~italian_payroll_engine.compensation.presence.models.DailyPresenceAllowance`,
a fund rate a :class:`~italian_payroll_engine.fund.health.models.ContractualFund` the
CCNL owes.  A CCNL with a family and no province, or a province no table
covers, is priced without them and names the gap; never a guessed province.
A family of ``listed_provinces`` (``CCNLMeta.territorial_coverage``) owes
nothing in a province no table covers: no gap.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.fund.health.models import cassa_edile_share
from italian_payroll_engine.territorial.element.rules import (
    allowance_of,
    daily_of,
    element_series,
    fund_of,
    in_force,
    shared,
)
from italian_payroll_engine.territorial.percentage.rules import with_counted_allowances

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.compensation.models import Allowance
    from italian_payroll_engine.compensation.presence.models import (
        DailyPresenceAllowance,
    )
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.territorial.models import (
        TerritorialElement,
        TerritorialTable,
    )

__all__ = [
    "TerritorialGap",
    "TerritorialOutcome",
    "table_for",
    "with_territorial_elements",
]

#: Kinds of element paid as an allowance of a level, at the level's amount.
_LEVEL_KINDS = frozenset({"hourly_allowance", "monthly_allowance"})

#: Why the provincial elements of a CCNL with a family are not paid.
TerritorialGap = Literal["work_province_unknown", "territorial_table_missing"]


@dataclass(frozen=True)
class TerritorialOutcome:
    """The CCNL with the elements of the province, and what is left out.

    Attributes:
        ccnl: The CCNL, with the elements of the table that apply.
        gap: Why no table was applied, ``None`` when one was or the CCNL
            has no family.
        table: Description of the table applied.
        unpriced: Codes of the elements of the table that apply to the
            worker and have no value on the day, or whose categories the
            unknown category of the worker leaves open.
    """

    ccnl: CCNL
    gap: TerritorialGap | None = None
    table: str | None = None
    unpriced: tuple[str, ...] = ()


def table_for(
    tables: Iterable[TerritorialTable], province: str
) -> TerritorialTable | None:
    """Return the table that covers ``province``.

    Returns:
        The table, ``None`` when none covers it.
    """
    return next((t for t in tables if province in t.provinces), None)


def _check_new(codes: Iterable[str], existing: Iterable[str], where: str) -> None:
    clash = sorted(set(codes) & set(existing))
    if clash:
        msg = f"territorial elements {clash} repeat codes of the {where} of the CCNL"
        raise DataIntegrityError(msg)


def with_territorial_elements(
    ccnl: CCNL,
    tables: Iterable[TerritorialTable],
    province: str | None,
    category: WorkerCategory | None,
    level_code: str,
    day: date,
    absent_days: Decimal = Decimal(0),
    shares: Mapping[str, Decimal] | None = None,
) -> TerritorialOutcome:
    """Return ``ccnl`` with the elements of the table of ``province``.

    ``absent_days`` are the days of absence of the month not counted as
    worked (:func:`~italian_payroll_engine.territorial.absence.rules.deducted_days`): an
    element with an ``absence_day_divisor`` loses them.  ``shares`` are the
    shares of its allowances the employer states owed, by code
    (``EmployerProfile.territorial_shares``): an allowance at a share of
    zero is not owed and left out, whatever its value on the day; a fund
    rate takes no share, and the share of the Cassa Edile sums in the INPS
    base of the CCNL (``cassa_edile_inps_base_share``).

    Returns:
        The outcome: ``ccnl`` unchanged and no gap when the CCNL has no
        family, or its family lists its provinces and none covers
        ``province``; unchanged with the gap when the province is unknown
        or no table covers it; else a copy paying the elements of the table that
        apply to the category on ``day``: each level holds the allowances
        of its own amounts, so the chain of an apprentice paid on a level
        below the destination (under-classification, the midpoint of two
        levels, a reference level) pays the amounts of that level, as the
        CCNL pays the apprentice as the lower level; the daily allowances,
        the fund rates and the unpriced elements are those of the level
        of the worker ``level_code``.  An element that repeats the code of
        an allowance of a level, a fund or a daily allowance of the CCNL
        raises :class:`~italian_payroll_engine.errors.DataIntegrityError`.
    """
    if ccnl.meta.territorial_family is None:
        return TerritorialOutcome(ccnl)
    if province is None:
        return TerritorialOutcome(ccnl, gap="work_province_unknown")
    table = table_for(tables, province)
    if table is None:
        return _without_table(ccnl)
    inps_share = cassa_edile_share(ccnl.parameters.cassa_edile_inps_base_share, day)
    shares = shares or {}
    daily, funds, unpriced = _run_wide(
        table, category, level_code, day, shares, inps_share
    )
    allowances = {
        lv.code: tuple(
            allowance
            for element in table.elements
            if element.kind in _LEVEL_KINDS
            for allowance in _priced(
                element,
                _state(element, category, lv.code, day, shares),
                table.description,
                absent_days,
            )
        )
        for lv in ccnl.levels
    }
    return TerritorialOutcome(
        _with(with_counted_allowances(ccnl, table), allowances, daily, funds),
        table=table.description,
        unpriced=unpriced,
    )


def _run_wide(
    table: TerritorialTable,
    category: WorkerCategory | None,
    level_code: str,
    day: date,
    shares: Mapping[str, Decimal],
    inps_share: Decimal,
) -> tuple[
    tuple[DailyPresenceAllowance, ...], tuple[ContractualFund, ...], tuple[str, ...]
]:
    """Return the daily allowances, funds and unpriced elements of the worker.

    Returns:
        The daily allowances and fund rates owed at the level of the
        worker ``level_code``, and the codes of the elements it leaves
        unpriced.
    """
    daily: list[DailyPresenceAllowance] = []
    funds: list[ContractualFund] = []
    unpriced: list[str] = []
    for element in table.elements:
        state = _state(element, category, level_code, day, shares)
        if state is None:
            continue
        series, share, priced = state
        if not priced:
            unpriced.append(element.code)
        elif element.kind == "fund_rate":
            funds.append(fund_of(element, series, inps_share))
        elif element.kind == "daily_allowance":
            daily.append(daily_of(element, shared(series, share)))
    return tuple(daily), tuple(funds), tuple(unpriced)


def _priced(
    element: TerritorialElement,
    state: tuple[TimeSeries, Decimal | None, bool] | None,
    description: str,
    absent_days: Decimal,
) -> tuple[Allowance, ...]:
    """Return the allowance of ``element`` a level pays, if priced.

    Returns:
        The allowance at the level's amounts and the employer's share;
        nothing when the level is not owed it or it is not priced.
    """
    if state is None or not state[2]:
        return ()
    return (
        allowance_of(element, shared(state[0], state[1]), description, absent_days),
    )


def _state(
    element: TerritorialElement,
    category: WorkerCategory | None,
    level_code: str,
    day: date,
    shares: Mapping[str, Decimal],
) -> tuple[TimeSeries, Decimal | None, bool] | None:
    """Return how ``element`` is paid to the worker on ``day``.

    Returns:
        ``None`` when it is not owed (another category, no amount for the
        level, ``not_applicable`` on the day, a share of zero), else its
        series, the share the employer states (never of a fund rate) and
        whether it is priced: ``False`` when the category of the worker or
        its value on the day is not known.
    """
    applies = element.applies_to(category)
    series = element_series(element, level_code)
    share = None if element.kind == "fund_rate" else shares.get(element.code)
    if applies is False or series is None or share == 0:
        return None
    valued = in_force((series, element.employee_rate), day)
    if valued is False:
        return None
    return series, share, applies is not None and valued is not None


def _without_table(ccnl: CCNL) -> TerritorialOutcome:
    """Return the outcome of a province no table of the family covers.

    Returns:
        No gap for a family of ``listed_provinces``, which owes nothing
        there; ``territorial_table_missing`` for one of ``every_province``.
    """
    if ccnl.meta.territorial_coverage == "listed_provinces":
        return TerritorialOutcome(ccnl)
    return TerritorialOutcome(ccnl, gap="territorial_table_missing")


def _with(
    ccnl: CCNL,
    allowances: Mapping[str, tuple[Allowance, ...]],
    daily: tuple[DailyPresenceAllowance, ...],
    funds: tuple[ContractualFund, ...],
) -> CCNL:
    parameters = ccnl.parameters
    for level in ccnl.levels:
        _check_new(
            (a.code for a in allowances[level.code]),
            (a.code for a in level.fixed_allowances),
            "allowances of the level",
        )
    _check_new(
        (d.code for d in daily),
        (d.code for d in parameters.daily_presence_allowances),
        "daily allowances",
    )
    _check_new(
        (f.code for f in funds), (f.code for f in parameters.health_funds), "funds"
    )
    levels = tuple(
        lv.model_copy(
            update={"fixed_allowances": (*lv.fixed_allowances, *allowances[lv.code])}
        )
        if allowances[lv.code]
        else lv
        for lv in ccnl.levels
    )
    parameters = parameters.model_copy(
        update={
            "daily_presence_allowances": (
                *parameters.daily_presence_allowances,
                *daily,
            ),
            "health_funds": (*parameters.health_funds, *funds),
        }
    )
    return ccnl.model_copy(update={"levels": levels, "parameters": parameters})
