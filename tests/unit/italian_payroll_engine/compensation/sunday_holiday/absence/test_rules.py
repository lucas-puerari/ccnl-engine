"""A holiday on a Sunday, in the sickness of a worker who rests on Monday.

Turismo art. 127 c. 4 pays the day.  1 November 2026 is a Sunday; 25 April
2027, a Sunday too, is paid on its own by L. 260/1949 art. 5.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.absence.rules import (
    worked_sundays,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_TURISMO = "turismo-federalberghi"
_ALL_SAINTS = date(2026, 11, 1)


def _sundays(
    month: tuple[int, int],
    rest: Weekday = Weekday.MONDAY,
    slug: str = _TURISMO,
    *,
    clause: bool = True,
    target: bool = True,
    patron: str | None = None,
) -> frozenset[date]:
    """Return the Sundays the sickness clause pays in ``month``.

    Returns:
        Those of the month alone.
    """
    ccnl = load_ccnl(slug)
    work = ccnl.work_rules
    assert work is not None
    assert work.sickness_rules is not None
    holiday = work.sickness_rules.holiday if target else None
    if not clause:
        bare = work.model_copy(update={"sunday_holidays": None})
        ccnl = ccnl.model_copy(update={"work_rules": bare})
    request = replace(
        _req(11, slug=_TURISMO, level="4"),
        weekly_rest_day=rest,
        period_id=PeriodId(*month),
        payment_date=date(*month, 27),
        employer=EmployerProfile(headcount=Headcount(50), patron_saint_day=patron),
    )
    ctx = SimpleNamespace(
        contract=SimpleNamespace(ccnl=ccnl),
        request=request,
        repo=SimpleNamespace(load_national_holidays=load_national_holidays),
    )
    found = worked_sundays(cast("RunContext", ctx), holiday)
    return frozenset(d for d in found if (d.year, d.month) == month)


def test_the_clause_pays_the_sunday_worked() -> None:
    """All Saints on the Sunday, and the patron saint of the employer."""
    assert _sundays((2026, 11)) == {_ALL_SAINTS}
    assert _sundays((2026, 11), patron="11-15") == {_ALL_SAINTS, date(2026, 11, 15)}


def test_nothing_for_the_rest_on_sunday_or_without_a_clause() -> None:
    """The Sunday of rest has its own quota; no clause, no target."""
    assert _sundays((2026, 11), Weekday.SUNDAY) == frozenset()
    assert _sundays((2026, 11), target=False) == frozenset()


@pytest.mark.parametrize("clause", [True, False])
def test_a_sunday_paid_on_its_own_stays_an_ordinary_day(clause: bool) -> None:
    """25 April 2027 has the quota of the law, on top of the sick day."""
    assert _sundays((2027, 4), clause=clause) == frozenset()


def test_without_a_clause_only_the_statutory_sundays_are_apart() -> None:
    """1 November is not among the four days of L. 260/1949 art. 5."""
    assert _sundays((2026, 11), clause=False) == {_ALL_SAINTS}


def test_a_clause_that_lists_the_sunday_pays_it_apart() -> None:
    """Commercio pays 1 November on a Sunday with a quota of its own."""
    assert _sundays((2026, 11), slug="commercio-confcommercio") == frozenset()
