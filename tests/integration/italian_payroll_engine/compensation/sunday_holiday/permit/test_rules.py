"""The holidays the worker takes as a permit in the place of the further day.

On 1 November 2026, a Sunday, fall both Ognissanti and the celebration of 4
November (L. 54/1977 art. 1 c. 2): the codes tell them apart, the date does
not.  Cooperative sociali C1, 1,545.21 a month: a 26th is 59.43, two are
118.86.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_policies, calculate_period
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import RunKind
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_SUNDAY = date(2026, 11, 1)


def _run(
    *permits: str,
    events: tuple[AbsenceEvent, ...] = (),
    slug: str = "cooperative-sociali",
    level: str = "C1",
    run: PayrollRun | None = None,
) -> PeriodResult:
    request = _req(
        11, *events, slug=slug, level=level, category=WorkerCategory.IMPIEGATO
    )
    request = replace(request, holidays_as_permit=permits)
    return calculate_period(
        request if run is None else replace(request, run=run),
        repo=BundledKnowledgeRepository(),
        resolver=bundled_policies(),
    )


def _decisions(result: PeriodResult) -> list[tuple[str, Decimal, str]]:
    return [
        (d.reason_code, Decimal(d.amount or 0), str(d.inputs["days"]))
        for d in result.decisions
        if d.capability == "sunday_holiday"
    ]


def test_the_permit_takes_the_place_of_one_day() -> None:
    """One 26th stays; the swapped day is recorded at zero."""
    paid, swapped = _run(), _run("11-04")
    assert _decisions(paid) == [
        ("ccnl_clause", Decimal("118.86"), "2026-11-01,2026-11-01")
    ]
    assert _decisions(swapped) == [
        ("ccnl_clause", Decimal("59.43"), "2026-11-01"),
        ("taken_as_permit", Decimal(0), "11-04:2026-11-01"),
    ]
    assert paid.period_gross - swapped.period_gross == Decimal("59.43")


def test_a_month_with_every_holiday_swapped_pays_no_day() -> None:
    """Formazione professionale art. 41 lets the worker swap each of them."""
    paid = _run(slug="formazione-professionale", level="V")
    swapped = _run("11-01", "11-04", slug="formazione-professionale", level="V")
    ((_, amount, _),) = _decisions(paid)
    assert _decisions(swapped) == [
        ("taken_as_permit", Decimal(0), "11-01:2026-11-01,11-04:2026-11-01")
    ]
    assert amount > 0
    assert paid.period_gross - swapped.period_gross == amount


def test_a_holiday_lost_in_an_absence_is_not_a_permit() -> None:
    """No further day is owed in an unjustified absence, nor a permit."""
    absence = AbsenceEvent(
        _SUNDAY, Decimal(8), end_date=_SUNDAY, reason="unjustified_absence"
    )
    with pytest.raises(InvalidInputError, match="in this run: none"):
        _run("11-04", events=(absence,))


def test_an_extra_month_run_pays_no_day_to_swap() -> None:
    """The thirteenth owes no holiday and records none."""
    run = PayrollRun(run_kind=RunKind.THIRTEENTH, month=11, year=2026)
    assert _decisions(_run("11-04", run=run)) == []
