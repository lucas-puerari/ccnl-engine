"""Legno arredamento Federlegno, ipotesi of 3 September 2026 (pp. 52-53).

The 39.00 at AS1 (parametro 134) from January 2027, riparametrato and
rounded as the table rounds the 95.00 of September 2026:

- AE1 (100): 39 x 100 / 134 = 29.104 -> 29.10; 1,301.59 + 29.10 = 1,330.69;
- AS1 (134): 1,728.95 + 39.00 = 1,767.95;
- AD3 (210): 39 x 210 / 134 = 61.119 -> 61.12; 2,685.16 + 61.12 = 2,746.28.

The una tantum of 100.00 of December 2026 for January - August: a worker
hired on 10 April 2026 counts April (by the 15th), five months: 62.50,
31.25 at 20 of 40 hours; one hired on 16 April counts from May, four: 50.00;
one hired on 15 February counts February, seven: 87.50; one hired in
October, after the period, nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.rules import una_tantum_events
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, PriorYearTaxFacts
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_LEGNO = load_ccnl("legno-arredamento-federlegno")


@pytest.mark.census("legno-arredamento-federlegno")
@pytest.mark.parametrize(
    ("level", "base"),
    [("AE1", "1330.69"), ("AS1", "1767.95"), ("AD3", "2746.28")],
)
def test_the_39_euro_of_january_2027(level: str, base: str) -> None:
    """The paga base of 2027 holds the riparametrato 39.00."""
    salary = _LEGNO.level_by_code(level).base_salary
    assert salary.value_at(date(2027, 1, 1)) == Decimal(base)
    assert salary.value_at(date(2026, 12, 1)) < Decimal(base)


@pytest.mark.census("legno-arredamento-federlegno")
@pytest.mark.parametrize(
    ("hired", "hours", "amount"),
    [
        (date(2026, 4, 10), None, "62.50"),
        (date(2026, 4, 10), "20", "31.25"),
        (date(2026, 4, 16), None, "50.00"),
        (date(2026, 2, 15), None, "87.50"),
        (date(2025, 6, 1), None, "100.00"),
        (date(2026, 10, 1), None, "0"),
    ],
)
def test_the_una_tantum_of_december_2026(
    hired: date, hours: str | None, amount: str
) -> None:
    """A month of a hire of the period counts when hired by the 15th."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2026, month=12),
            payment_date=date(2026, 12, 18),
            level_code="AS1",
            employment_period=EmploymentPeriod(hired),
            contract_type=Permanent(),
            weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=None if hours is None else WeeklyHours(Decimal(40)),
            prior_year=PriorYearTaxFacts(),
            una_tantum_reduced_months=None,
            roles=frozenset(),
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
        ),
    )
    events, met = una_tantum_events(request, _LEGNO, RunKind.REGULAR)
    assert [una.code for una in met] == ["UT_2026"]
    assert sum((e.amount for e in events), Decimal(0)) == Decimal(amount)
