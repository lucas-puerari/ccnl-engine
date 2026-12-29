"""Runs of 2026 of an operaio agricolo or florovivaista, by sector."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from italian_payroll_engine import EmployerProfile, Headcount, PeriodFacts
from italian_payroll_engine.inputs import (
    ContributableHours,
    FixedTerm,
    SecondLevelAgreement,
    SecondLevelElement,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

__all__ = [
    "AGRI",
    "FLOWERS",
    "PART_TIME",
    "agri_run",
    "otd_run",
    "posted",
    "provincial",
]

AGRI = "operai-agricoli-florovivaisti"
FLOWERS = "florovivaisti"
PART_TIME: dict[str, Any] = {
    "weekly_hours": WeeklyHours(Decimal(24)),
    "full_time_weekly_hours": WeeklyHours(Decimal(39)),
}


def provincial(monthly: str, since: date = date(2026, 1, 1)) -> SecondLevelElement:
    """Return the excess of the contratto provinciale over the minimo.

    Returns:
        A territorial element of ``monthly`` from ``since``.
    """
    return SecondLevelElement(
        code="contratto_provinciale",
        monthly=Decimal(monthly),
        agreement=SecondLevelAgreement.TERRITORIAL,
        valid_from=since,
    )


def agri_run(
    *events: WorkEvent,
    sector: str | None = "agricoli",
    level: str = "Area2",
    element: SecondLevelElement | None = None,
    firm: dict[str, Any] | None = None,
    **fields: Any,  # noqa: ANN401
) -> PeriodResult:
    """Return a run of a firm of ten that pays EBAN, the worker hired in January 2020.

    Without ``element`` the wage of the province is the minimo di area.
    ``fields`` replaces fields of the ``Employment`` and of the run, ``firm``
    adds facts of the ``EmployerProfile``.

    Returns:
        The regular run of March 2026 by default.
    """
    facts: dict[str, Any] = {
        "contractual_funds": frozenset({"eban", "eban_otd"}),
        "provincial_pay_element": element is not None,
        "second_level_elements": () if element is None else (element,),
        **(firm or {}),
    }
    return commercio_run(
        *events,
        employer=EmployerProfile(headcount=Headcount(10), subsector=sector, **facts),
        **{
            "ccnl_id": AGRI,
            "level_code": level,
            "category": WorkerCategory.OPERAIO,
            **fields,
        },
    )


def otd_run(hours: str, *events: WorkEvent, **fields: Any) -> PeriodResult:  # noqa: ANN401
    """Return the month of a fixed-term worker of ``hours`` ordinary hours.

    Returns:
        The run of :func:`agri_run`.
    """
    worked = PeriodFacts(ordinary_hours_worked=ContributableHours(Decimal(hours)))
    fields.setdefault("contract_type", FixedTerm(renewals=0))
    return agri_run(*events, facts=worked, **fields)


def posted(result: PeriodResult) -> dict[str, Decimal]:
    """Return the amounts of the run by item, without the name of the run.

    Returns:
        ``base_salary``, ``seniority``, ``evt0``, ``evt0_hours``...
    """
    found: dict[str, Decimal] = {}
    for item in result.pay_items:
        head, _, tail = item.item_id.partition("2026-")
        found[head.rstrip("_") or tail.partition("_")[2]] = item.amount
    return found
