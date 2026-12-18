"""Union dues withheld on a signed delegation, as four CCNLs set them.

- FIPE art. 53 c. 1 (CCNL of 8 February 2018, p. 56): "non sarà inferiore
  all'1% della paga base e contingenza in atto al primo gennaio di ciascun
  anno e per 14 mensilità";
- Turismo art. 47 c. 1 (CCNL of 20 February 2010, p. 82): "nella misura
  dell'uno per cento della paga base e contingenza in atto al 1° gennaio di
  ciascun anno e per quattordici mensilità";
- Sanità privata AIOP-ARIS art. 80 (CCNL of 8 October 2020, p. 102): "una
  quota mensile pari all'1% della paga base e contingenza per 12
  mensilità";
- Gas acqua art. 8 c. 3 (CCNL of 8 May 2025, p. 28): "l'1% sui minimi
  tabellari integrati", withheld "di norma mensilmente".

July 2026, a delegation from January:
- FIPE level 5: 1% of 1543.86 on 1 January = 15.44, on the July payslip
  (1580.09 since June) and on the quattordicesima;
- Turismo level 4: 1% of 1660.69 on 1 January = 16.61, the same;
- Sanità privata level C: 1% of 1803.61 = 18.04, none on the tredicesima;
- Gas acqua level 3: 1% of 2191.09 = 21.91, none on the tredicesima.
The dues come off the net only: the gross and the taxes do not change.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollRun
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId


def _run(
    ccnl_id: str,
    level: str,
    run: PayrollRun | None = None,
    start: date | None = date(2026, 1, 1),
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=7),
            payment_date=date(2026, 7, 27),
            ccnl_id=ccnl_id,
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            union_dues_from=start,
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
    ("ccnl_id", "level", "extra", "dues", "on_extra"),
    [
        ("pubblici-esercizi-fipe-angem", "5", "fourteenth", "15.44", "15.44"),
        ("turismo-federalberghi", "4", "fourteenth", "16.61", "16.61"),
        ("sanita-privata-aiop-aris", "C", "thirteenth", "18.04", "0"),
        ("gas-acqua-utilitalia", "3", "thirteenth", "21.91", "0"),
    ],
    ids=[
        "pubblici-esercizi-fipe-angem",
        "turismo-federalberghi",
        "sanita-privata-aiop-aris",
        "gas-acqua-utilitalia",
    ],
)
def test_the_dues_of_the_ccnl_come_off_the_net(
    ccnl_id: str, level: str, extra: str, dues: str, on_extra: str
) -> None:
    """The monthly payslip, then the extra month the CCNL counts or not."""
    plain = _run(ccnl_id, level, start=None)
    delegated = _run(ccnl_id, level)
    extra_run = getattr(PayrollRun, extra)(year=2026, payment_month=7)

    assert _dues(plain) == Decimal(0)
    assert _dues(delegated) == Decimal(dues)
    assert delegated.period_gross == plain.period_gross
    assert delegated.period_net == plain.period_net - Decimal(dues)
    assert _dues(_run(ccnl_id, level, extra_run)) == Decimal(on_extra)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_delegation_from_a_later_month_withholds_nothing_before() -> None:
    """A delegation from August 2026 leaves the July payslip whole."""
    late = _run("pubblici-esercizi-fipe-angem", "5", start=date(2026, 8, 1))

    assert _dues(late) == Decimal(0)
    assert not [d for d in late.decisions if d.capability == "union_dues"]
