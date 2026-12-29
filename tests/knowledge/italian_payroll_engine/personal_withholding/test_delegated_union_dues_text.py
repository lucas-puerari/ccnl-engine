"""Commercio and Confesercenti art. 35, DMO art. 31: the dues of a delegation.

"L'azienda provvederà altresì alla trattenuta del contributo associativo
sindacale ai dipendenti che ne facciano richiesta mediante consegna di una
lettera di delega [...] La lettera di delega conterrà l'indicazione
dell'ammontare del contributo da trattenere": no share of the pay, the amount
the worker signed.  The clause does not say on how many payments: the monthly
payslips withhold it, the tredicesima and the quattordicesima do not.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = [
    pytest.mark.census("commercio-confcommercio"),
    pytest.mark.census("dmo-federdistribuzione"),
    pytest.mark.census("terziario-confesercenti"),
]

_THREE = pytest.mark.parametrize(
    ("ccnl_id", "level"),
    [
        ("commercio-confcommercio", "3"),
        ("terziario-confesercenti", "III"),
        ("dmo-federdistribuzione", "III"),
    ],
    ids=["commercio", "confesercenti", "dmo"],
)


def _run(
    ccnl_id: str,
    level: str,
    start: date | None,
    amount: str | None = None,
    run: PayrollRun | None = None,
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=7),
            payment_date=date(2026, 7, 27),
            ccnl_id=ccnl_id,
            level_code=level,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            union_dues_from=start,
            union_dues_amount=None if amount is None else Decimal(amount),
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


@_THREE
def test_the_amount_of_the_delegation(ccnl_id: str, level: str) -> None:
    """19.82 a month from July: off the net, on the monthly payslip alone."""
    july = date(2026, 7, 1)
    plain = _run(ccnl_id, level, None)
    delegated = _run(ccnl_id, level, july, "19.82")
    fourteenth = PayrollRun.fourteenth(year=2026, payment_month=6)

    assert _dues(plain) == Decimal(0)
    assert _dues(delegated) == Decimal("19.82")
    assert delegated.period_gross == plain.period_gross
    assert delegated.period_net == plain.period_net - Decimal("19.82")
    assert _dues(_run(ccnl_id, level, date(2026, 8, 1), "19.82")) == Decimal(0)
    assert _dues(
        _run(ccnl_id, level, date(2026, 6, 1), "19.82", fourteenth)
    ) == Decimal(0)


@_THREE
def test_the_amount_not_stated(ccnl_id: str, level: str) -> None:
    """The run asks for the amount: the CCNL gives none."""
    result = _run(ccnl_id, level, date(2026, 7, 1))
    asked = [i for i in result.issues if i.code == "union_dues_amount_unknown"]

    assert _dues(result) == Decimal(0)
    assert [(i.fact, i.blocks) for i in asked] == [("union_dues_amount", True)]
