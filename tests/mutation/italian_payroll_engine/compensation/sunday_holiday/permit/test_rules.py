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

from italian_payroll_engine.compensation.sunday_holiday.models import SundayHolidayPay
from italian_payroll_engine.compensation.sunday_holiday.permit.rules import permit_days
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.period.facts.inputs import PeriodFacts
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_policies, calculate_period
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import RunKind
from tests.mutation.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_SUNDAY = date(2026, 11, 1)
_SAINTS = ("11-01", _SUNDAY)
_FOURTH = ("11-04", _SUNDAY)
_OWED = [_SAINTS, _FOURTH]


def _clause(*swappable: str) -> SundayHolidayPay:
    return SundayHolidayPay(
        holidays=("11-01", "11-04"),
        permit_on_request=swappable,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )


@pytest.mark.parametrize(
    ("clause", "stated", "taken"),
    [
        (_clause("11-04"), ("11-04",), [_FOURTH]),
        (_clause("11-01", "11-04"), ("11-01",), [_SAINTS]),
        (_clause("11-01", "11-04"), ("11-04", "11-01"), [_FOURTH, _SAINTS]),
        (_clause("11-04"), (), []),
        (None, (), []),
    ],
    ids=["fourth", "saints", "both", "none-stated", "no-clause"],
)
def test_the_stated_holidays_are_taken(
    clause: SundayHolidayPay | None,
    stated: tuple[str, ...],
    taken: list[tuple[str, date]],
) -> None:
    """Only the codes stated, each with its day."""
    assert permit_days(clause, _OWED, stated) == taken


@pytest.mark.parametrize(
    ("clause", "owed", "stated", "refused", "listed"),
    [
        (_clause("11-04"), _OWED, ("11-01",), "11-01", "11-04"),
        (_clause("11-04"), _OWED, ("11-04", "11-01"), "11-01", "11-04"),
        (_clause("11-04"), [_SAINTS], ("11-04",), "11-04", "none"),
        (_clause("11-01", "11-04"), _OWED, ("06-02",), "06-02", "11-01, 11-04"),
        (_clause("11-01"), _OWED, ("06-02", "patron"), "06-02, patron", "11-01"),
        (None, _OWED, ("11-04",), "11-04", "none"),
    ],
    ids=["clause", "one-of-two", "not-owed", "lists-both", "two-refused", "no-clause"],
)
def test_another_holiday_is_refused(
    clause: SundayHolidayPay | None,
    owed: list[tuple[str, date]],
    stated: tuple[str, ...],
    refused: str,
    listed: str,
) -> None:
    """A code the CCNL does not let swap, or not owed in the run."""
    with pytest.raises(InvalidInputError) as caught:
        permit_days(clause, owed, stated)
    assert caught.value.field == "PeriodFacts.holidays_as_permit"
    assert caught.value.feature == "sunday_holiday"
    assert str(caught.value).startswith(
        f"PeriodFacts.holidays_as_permit: {refused} is not a holiday the run owes a "
        "further day for and the CCNL lets the worker take as a permit; in this "
        f"run: {listed}"
    )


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


def test_the_fact_is_a_tuple_of_codes_each_once() -> None:
    """A list is stored as a tuple; a wrong type or a repeated code is refused."""
    assert PeriodFacts().holidays_as_permit == ()
    listed = PeriodFacts(holidays_as_permit=["11-04", "11-01"])  # type: ignore[arg-type]
    assert listed.holidays_as_permit == ("11-04", "11-01")
    path = "PeriodFacts.holidays_as_permit"
    for wrong, field in (
        ("11-04", path),
        ((4,), f"{path}[0]"),
        (("11-04", "11-04"), path),
    ):
        with pytest.raises(InvalidInputError) as caught:
            PeriodFacts(holidays_as_permit=wrong)  # type: ignore[arg-type]
        assert caught.value.field == field
        assert caught.value.feature == "period_facts"
    with pytest.raises(InvalidInputError, match="each holiday once"):
        PeriodFacts(holidays_as_permit=("11-04", "11-04"))
