"""Union dues withheld on a signed delegation, as the CCNLs set them.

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
  tabellari integrati", withheld "di norma mensilmente";
- Logistica art. 41 parte III (testo unico 2025, pp. 58-59), for both of its
  bundles: "non potrà essere inferiore all'1% del minimo tabellare
  conglobato", "su tutte le mensilità (comprese 13ª e 14ª)";
- Tessile SMI art. 21 (p. 26): "nella msura dell'1%, calcolato
  sull'elemento retributivo nazionale in vigore alle singole scadenze
  mensili", on 13 payments as the delegation form of p. 27 states;
- Multiservizi art. 61 C (p. 74): "nella misura dell'1% della retribuzione
  tabellare e indennità di contingenza per 14 mensilità".

July 2026, a delegation from January:
- FIPE level 5: 1% of 1543.86 on 1 January = 15.44, on the July payslip
  (1580.09 since June) and on the quattordicesima;
- Turismo level 4: 1% of 1660.69 on 1 January = 16.61, the same;
- Sanità privata level C: 1% of 1803.61 = 18.04, none on the tredicesima;
- Gas acqua level 3: 1% of 2191.09 = 21.91, none on the tredicesima;
- Logistica level 5: 1% of the minimo 1738.31 = 17.38, also on the
  quattordicesima; the EPA and the EDR of 2021 are no minimo conglobato;
- Logistica viaggiante L119: 1% of the minimo 1762.98 = 17.63, also on the
  tredicesima;
- Tessile SMI operaio level 3: 1% of 1853.17 = 18.53, also on the
  tredicesima;
- Multiservizi operaio level 3: 1% of 843.55 + 515.42 of contingenza =
  13.59, also on the quattordicesima; the EDR is out of the base; in the
  cooperatives 924.74 since May 2026, 14.40.
The dues come off the net only: the gross and the taxes do not change.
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


def _run(
    ccnl_id: str,
    level: str,
    run: PayrollRun | None = None,
    start: date | None = date(2026, 1, 1),
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=7),
            payment_date=date(2026, 7, 27),
            ccnl_id=ccnl_id,
            level_code=level,
            category=category,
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


_OP = WorkerCategory.OPERAIO
_IMP = WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("ccnl_id", "level", "category", "extra", "dues", "on_extra"),
    [
        ("pubblici-esercizi-fipe-angem", "5", _IMP, "fourteenth", "15.44", "15.44"),
        ("turismo-federalberghi", "4", _IMP, "fourteenth", "16.61", "16.61"),
        ("sanita-privata-aiop-aris", "C", _IMP, "thirteenth", "18.04", "0"),
        ("gas-acqua-utilitalia", "3", _IMP, "thirteenth", "21.91", "0"),
        ("logistica-trasporto-confetra", "5", _IMP, "fourteenth", "17.38", "17.38"),
        (
            "logistica-trasporto-confetra-viaggiante",
            "L119",
            _OP,
            "thirteenth",
            "17.63",
            "17.63",
        ),
        ("tessile-smi", "3", _OP, "thirteenth", "18.53", "18.53"),
        ("multiservizi-anip", "3", _OP, "fourteenth", "13.59", "13.59"),
        (
            "multiservizi-cooperative-confapi",
            "3",
            _OP,
            "fourteenth",
            "14.40",
            "14.40",
        ),
    ],
    ids=[
        "pubblici-esercizi-fipe-angem",
        "turismo-federalberghi",
        "sanita-privata-aiop-aris",
        "gas-acqua-utilitalia",
        "logistica-trasporto-confetra",
        "logistica-trasporto-confetra-viaggiante",
        "tessile-smi",
        "multiservizi-anip",
        "multiservizi-cooperative-confapi",
    ],
)
def test_the_dues_of_the_ccnl_come_off_the_net(
    ccnl_id: str,
    level: str,
    category: WorkerCategory,
    extra: str,
    dues: str,
    on_extra: str,
) -> None:
    """The monthly payslip, then the extra month the CCNL counts or not."""
    plain = _run(ccnl_id, level, start=None, category=category)
    delegated = _run(ccnl_id, level, category=category)
    extra_run = getattr(PayrollRun, extra)(year=2026, payment_month=6)

    assert _dues(plain) == Decimal(0)
    assert _dues(delegated) == Decimal(dues)
    assert delegated.period_gross == plain.period_gross
    assert delegated.period_net == plain.period_net - Decimal(dues)
    assert _dues(_run(ccnl_id, level, extra_run, category=category)) == Decimal(
        on_extra
    )


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_delegation_from_a_later_month_withholds_nothing_before() -> None:
    """A delegation from August 2026 leaves the July payslip whole."""
    late = _run("pubblici-esercizi-fipe-angem", "5", start=date(2026, 8, 1))

    assert _dues(late) == Decimal(0)
    assert not [d for d in late.decisions if d.capability == "union_dues"]
