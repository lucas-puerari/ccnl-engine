"""Pay the elements of the provincial table of the work province.

The table of the province (:class:`~ccnl_engine.territorial.models.TerritorialTable`)
is rewritten into the models the pay paths already read: an hourly or
monthly allowance becomes an :class:`~ccnl_engine.compensation.models.Allowance`
of the level, a daily allowance a
:class:`~ccnl_engine.compensation.presence.models.DailyPresenceAllowance`,
a fund rate a :class:`~ccnl_engine.fund.health.models.ContractualFund` the
CCNL owes.  A CCNL with a family and no province, or a province no table
covers, is priced without them and names the gap; never a guessed province.
A family of ``listed_provinces`` (``CCNLMeta.territorial_coverage``) owes
nothing in a province no table covers: no gap.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

from ccnl_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from ccnl_engine.compensation.models import Allowance
from ccnl_engine.compensation.presence.models import DailyPresenceAllowance
from ccnl_engine.errors import DataIntegrityError
from ccnl_engine.fund.health.models import ContractualFund, FundAmount
from ccnl_engine.territorial.absence import less_absences

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.territorial.models import TerritorialElement, TerritorialTable

__all__ = [
    "TerritorialGap",
    "TerritorialOutcome",
    "table_for",
    "with_territorial_elements",
]

#: Why the provincial elements of a CCNL with a family are not paid.
TerritorialGap = Literal["work_province_unknown", "territorial_table_missing"]
_MONTHS = 12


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


def _in_force(series: Iterable[TimeSeries | None], day: date) -> bool | None:
    """Whether the element of ``series`` has a value on ``day``.

    Returns:
        ``True`` when every series has a value on the day, ``False`` when
        one is ``not_applicable`` then, ``None`` when one has no value (it
        starts later or has a missing or unknown gap).
    """
    periods = [s.period_at(day) for s in series if s is not None]
    if any(
        p is not None and p.gap_kind is SalaryGapKind.NOT_APPLICABLE for p in periods
    ):
        return False
    if any(p is None or p.value is None for p in periods):
        return None
    return True


def _series(element: TerritorialElement, level_code: str) -> TimeSeries | None:
    if element.kind == "fund_rate":
        return element.employer_rate
    return element.amount_for(level_code)


def _allowance(
    element: TerritorialElement,
    series: TimeSeries,
    table: str,
    absent_days: Decimal,
) -> Allowance:
    series = less_absences(element.absence_day_divisor, series, absent_days)
    hourly = element.kind == "hourly_allowance"
    zero = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=series.periods[0].valid_from,
                valid_until=None,
                value=Decimal(0),
            ),
        )
    )
    allowance = Allowance(
        code=element.code,
        description=f"{element.description} ({table})",
        monthly=zero if hourly else series,
        hourly=series if hourly else None,
        months_per_year=None if element.extra_months else _MONTHS,
        tfr_relevant=element.tfr_relevant,
        territorial=element.percentage_base,
        # Its days of absence are taken off already: no daily quota of an
        # absence deducts it again.
        absence_relevant=element.absence_day_divisor is None,
        provenance=element.provenance,
    )
    declared = element.apprenticeship_pct_relevant
    if declared is None:
        return allowance
    return allowance.model_copy(update={"apprenticeship_pct_relevant": declared})


def _daily(element: TerritorialElement, series: TimeSeries) -> DailyPresenceAllowance:
    return DailyPresenceAllowance(
        code=element.code,
        description=element.description,
        rate=series,
        day_kind=element.day_kind,
        tfr_relevant=element.tfr_relevant,
        provenance=element.provenance,
    )


def _fund(element: TerritorialElement, series: TimeSeries) -> ContractualFund:
    employee = element.employee_rate
    return ContractualFund(
        code=element.code,
        description=element.description,
        categories=element.categories,
        rate_allowances=element.rate_allowances,
        employer=FundAmount(rate=series),
        employee=None if employee is None else FundAmount(rate=employee),
        extra_months=element.extra_months,
        provenance=element.provenance,
    )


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
) -> TerritorialOutcome:
    """Return ``ccnl`` with the elements of the table of ``province``.

    ``absent_days`` are the days of absence of the month not counted as
    worked (:func:`~ccnl_engine.territorial.absence.deducted_days`): an
    element with an ``absence_day_divisor`` loses them.

    Returns:
        The outcome: ``ccnl`` unchanged and no gap when the CCNL has no
        family, or its family lists its provinces and none covers
        ``province``; unchanged with the gap when the province is unknown
        or no table covers it; else a copy paying the elements of the table that
        apply to the category and the level on ``day``.  An element that
        repeats the code of an allowance of the level, a fund or a daily
        allowance of the CCNL raises
        :class:`~ccnl_engine.errors.DataIntegrityError`.
    """
    if ccnl.meta.territorial_family is None:
        return TerritorialOutcome(ccnl)
    if province is None:
        return TerritorialOutcome(ccnl, gap="work_province_unknown")
    table = table_for(tables, province)
    if table is None:
        return _without_table(ccnl)
    allowances: list[Allowance] = []
    daily: list[DailyPresenceAllowance] = []
    funds: list[ContractualFund] = []
    unpriced: list[str] = []
    for element in table.elements:
        applies = element.applies_to(category)
        series = _series(element, level_code)
        if applies is False or series is None:
            continue
        in_force = _in_force((series, element.employee_rate), day)
        if in_force is False:
            continue
        if applies is None or in_force is None:
            unpriced.append(element.code)
        elif element.kind == "fund_rate":
            funds.append(_fund(element, series))
        elif element.kind == "daily_allowance":
            daily.append(_daily(element, series))
        else:
            allowances.append(
                _allowance(element, series, table.description, absent_days)
            )
    return TerritorialOutcome(
        _with(ccnl, level_code, allowances, daily, funds),
        table=table.description,
        unpriced=tuple(unpriced),
    )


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
    level_code: str,
    allowances: list[Allowance],
    daily: list[DailyPresenceAllowance],
    funds: list[ContractualFund],
) -> CCNL:
    parameters = ccnl.parameters
    level = ccnl.level_by_code(level_code)
    _check_new(
        (a.code for a in allowances),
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
        lv.model_copy(update={"fixed_allowances": (*lv.fixed_allowances, *allowances)})
        if lv.code == level_code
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
