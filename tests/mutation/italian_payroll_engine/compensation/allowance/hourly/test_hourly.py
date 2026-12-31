"""An allowance quoted per hour, on the hours of the month its clause counts.

Edilizia ANCE art. 38 (testo coordinato 2025, PDF p. 39): the EVR "sulle ore
di lavoro ordinario effettivamente lavorate, per un massimo di 173".  At 0.35
an hour: 172 hours 60.20, 173 hours 60.55, 184 hours 60.55 and not 64.40.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.hourly.rules import (
    pay_hourly_allowances,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.errors import MissingRequiredFactError

_JANUARY = date(2026, 1, 1)


def _series(value: str) -> TimeSeries:
    period = ValidityPeriod(valid_from=_JANUARY, valid_until=None, value=Decimal(value))
    return TimeSeries(periods=(period,))


def _evr(cap: int | None) -> Allowance:
    return Allowance(
        code="evr",
        description="elemento variabile della retribuzione",
        monthly=_series("0"),
        hourly=_series("0.35"),
        month_hours_cap=cap,
    )


@pytest.mark.parametrize(
    ("cap", "hours", "paid"),
    [
        (173, "172", "60.20"),
        (173, "173", "60.55"),
        (173, "184", "60.55"),
        (None, "184", "64.40"),
    ],
)
def test_the_hours_past_the_cap_are_not_paid(
    cap: int | None, hours: str, paid: str
) -> None:
    """184 hours, the 23 days of July 2026, pay 173."""
    chain = MonthlyPayChain(
        base=Decimal(0), seniority=Decimal(0), allowances=((_evr(cap), Decimal(0)),)
    )
    found = pay_hourly_allowances(chain, Decimal(hours), date(2026, 7, 1))
    assert [value for _, value in found.allowances] == [Decimal(paid)]


def test_missing_paid_hours_is_a_base_salary_fact() -> None:
    """Without hours the EUR .35 rate does not become an assumed earning."""
    chain = MonthlyPayChain(Decimal(0), Decimal(0), ((_evr(173), Decimal(0)),))
    with pytest.raises(MissingRequiredFactError) as caught:
        pay_hourly_allowances(chain, None, _JANUARY)
    assert (caught.value.code, caught.value.feature) == (
        "missing_required_fact",
        "base_salary",
    )
