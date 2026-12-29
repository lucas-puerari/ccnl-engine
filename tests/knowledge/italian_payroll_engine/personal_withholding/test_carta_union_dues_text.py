"""Carta e cartone art. 11, the union dues on delegation.

CCNL of 28 July 2021 (IPSOA reproduction, sha256 fb3e0cce..., p. 8): "la
trattenuta in percentuale nella misura dell'1% sullo stipendio o salario
contrattuale [...] rapportata su un numero convenzionale di 173 ore mensili
per gli operai e sullo stipendio contrattuale per gli impiegati e sarà
effettuata ogni mese".  The hourly divisor is 173, so the monthly salary is
the 173 hours of the operaio; the article names no extra month, so the
tredicesima bears none.

July 2026: operaio E, 1% of 1,469.67 = 14.6967 = 14.70; impiegato C1, 1% of
1,980.11 = 19.8011 = 19.80.  The dues come off the net only.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("carta-cartone-assocarta")

_CCNL = "carta-cartone-assocarta"


def _run(
    level: str,
    category: WorkerCategory,
    *,
    delegated: bool = True,
    run: PayrollRun | None = None,
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=7),
            payment_date=date(2026, 7, 27),
            ccnl_id=_CCNL,
            level_code=level,
            category=category,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            union_dues_from=date(2026, 1, 1) if delegated else None,
            run=run,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _dues(result: PeriodResult) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.source_item_id.startswith("union_dues_")
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("level", "category", "dues"),
    [("E", WorkerCategory.OPERAIO, "14.70"), ("C1", WorkerCategory.IMPIEGATO, "19.80")],
    ids=["operaio-173-hours", "impiegato"],
)
def test_one_percent_of_the_contractual_salary_each_month(
    level: str, category: WorkerCategory, dues: str
) -> None:
    """1% of the monthly salary, off the net, the gross unchanged."""
    plain = _run(level, category, delegated=False)
    delegated = _run(level, category)

    assert _dues(plain) == Decimal(0)
    assert _dues(delegated) == Decimal(dues)
    assert delegated.period_gross == plain.period_gross
    assert delegated.period_net == plain.period_net - Decimal(dues)


def test_the_tredicesima_bears_no_dues() -> None:
    """Art. 11 withholds "ogni mese": the extra month is left whole."""
    extra = PayrollRun.thirteenth(year=2026, payment_month=7)

    assert _dues(_run("E", WorkerCategory.OPERAIO, run=extra)) == Decimal(0)
