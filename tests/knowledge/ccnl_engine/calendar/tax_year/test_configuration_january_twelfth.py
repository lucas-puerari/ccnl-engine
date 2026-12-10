"""December pay cashed on 12 or 13 January: which tax year it belongs to.

Art. 51 c. 1 TUIR: "si considerano percepiti nel periodo d'imposta anche
le somme e i valori in genere, corrisposti dai datori di lavoro entro il
giorno 12 del mese di gennaio del periodo d'imposta successivo a quello cui
si riferiscono".  The December 2026 pay paid on 12 January 2027 is 2026
income, and the last payment of 2026, so it takes the conguaglio; paid on
13 January it is 2027 income and the conguaglio of 2026 falls on the last
payment made in 2026, the tredicesima of 28 December.

Federmeccanica C3 impiegato hired on 1 January 2026, resident in Alghero,
paid 2,211.43 a month from 1 June 2026 (Ipotesi di accordo per il rinnovo
del CCNL, 22 novembre 2025, p. 2: "C3 2.211,43 2.271,01 2.335,88"), the
tredicesima the pay of December.
A tredicesima that is not the conguaglio is withheld "senza tener conto
delle detrazioni" at the rates of the monthly brackets (art. 23 c. 2
lett. b DPR 600/1973): 2,211.43 less the worker INPS of 9.49% on 2,211,
209.82, is 2,001.61, below 28,000 / 12, so 23%: 460.37.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from functools import cache

import pytest

from ccnl_engine import CompetenceYearResult, PayrollEngine, PeriodResult
from ccnl_engine.inputs import WorkerCategory
from tests.knowledge.ccnl_engine.builders_configuration import (
    federmeccanica_c3,
    year,
)

_ENGINE = PayrollEngine.bundled()
_D = Decimal
_DECEMBER = "2026-12-regular"
_THIRTEENTH = "2026-12-thirteenth"


def _cent(amount: Decimal) -> Decimal:
    return amount.quantize(_D("0.01"), rounding=ROUND_HALF_UP)


@cache
def _december_paid_on(day: int) -> CompetenceYearResult:
    return _ENGINE.calculate_competence_year(
        year(
            federmeccanica_c3(WorkerCategory.IMPIEGATO),
            payment_dates={_DECEMBER: date(2027, 1, day)},
        )
    )


def _run(result: CompetenceYearResult, run_id: str) -> PeriodResult:
    (found,) = (r for r in result.period_results if r.run and r.run.run_id == run_id)
    return found


def _items(result: PeriodResult) -> dict[str, Decimal]:
    run_id = result.run.run_id if result.run else ""
    return {i.item_id.removesuffix(f"_{run_id}"): i.amount for i in result.pay_items}


def test_paid_on_12_january_the_december_pay_is_2026_income() -> None:
    """The run closes in tax year 2026 and is its conguaglio."""
    result = _december_paid_on(12)
    december = _run(result, _DECEMBER)

    assert december.payment_date == date(2027, 1, 12)
    assert december.closing_state.tax_year == 2026
    assert [str(p) for p in result.conguagli] == [f"{_DECEMBER}@2027-01-12"]
    assert [str(p) for p in result.closing_state.cash.payments][-2:] == [
        f"{_THIRTEENTH}@2026-12-28",
        f"{_DECEMBER}@2027-01-12",
    ]


def test_paid_on_12_january_the_tredicesima_is_withheld_without_deductions() -> None:
    """2,211.43 - 209.82 = 2,001.61 at 23%: 460.37."""
    thirteenth = _run(_december_paid_on(12), _THIRTEENTH)

    inps = _cent(_D(2211) * _D("0.0949"))
    assert (thirteenth.period_gross, inps) == (_D("2211.43"), _D("209.82"))
    assert thirteenth.contribution_breakdown.employee == inps
    assert _items(thirteenth)["irpef"] == _cent((_D("2211.43") - inps) * _D("0.23"))


def test_paid_on_13_january_the_december_pay_is_2027_income() -> None:
    """The run opens tax year 2027; the tredicesima settles 2026."""
    result = _december_paid_on(13)
    december = _run(result, _DECEMBER)

    assert december.closing_state.tax_year == 2027
    assert [str(p) for p in result.conguagli] == [f"{_THIRTEENTH}@2026-12-28"]
    assert _run(result, _THIRTEENTH).closing_state.tax_year == 2026
    assert [str(p) for p in december.closing_state.cash.payments] == [
        f"{_DECEMBER}@2027-01-13"
    ]
    assert december.closing_state.cash.prior_competence_payments == (
        december.closing_state.cash.payments
    )


def test_the_day_moves_the_conguaglio_not_the_pay() -> None:
    """Both December runs pay the same gross and INPS: only the tax differs."""
    on_12 = _run(_december_paid_on(12), _DECEMBER)
    on_13 = _run(_december_paid_on(13), _DECEMBER)

    assert on_12.period_gross == on_13.period_gross == _D("2211.43")
    assert on_12.contribution_breakdown == on_13.contribution_breakdown
    assert _run(_december_paid_on(12), _THIRTEENTH).tax_computation != (
        _run(_december_paid_on(13), _THIRTEENTH).tax_computation
    )


@pytest.mark.xfail(
    strict=True,
    reason=(
        "Engine bug: the surtax installments of a run are placed in their window "
        "by the competence month, not by the month the run is cashed in. "
        "period/step/input/services.py passes request.period_id.month (12) as "
        "run_month; SurtaxObligation.post pairs it with the tax year of the "
        "payment (2027), and month 12 is past the last month of every window, so "
        "the December 2026 pay cashed on 13 January 2027 withholds the whole "
        "2026 regional surtax, the whole municipal saldo and the whole 2027 "
        "municipal acconto, which D.Lgs. 360/1998 art. 1 c. 5 withholds only "
        "from March."
    ),
)
def test_paid_on_13_january_the_december_pay_withholds_no_acconto() -> None:
    """The acconto of 2027 starts in March; the saldi run in installments.

    The first payment of 2027 withholds no municipal acconto, and at most
    one of the eleven installments of the 2026 regional surtax.
    """
    result = _december_paid_on(13)
    december = _items(_run(result, _DECEMBER))
    (regional,) = (
        d.amount
        for d in _run(result, _THIRTEENTH).decisions
        if d.capability == "addizionale_regionale"
        and d.inputs.get("table") is not None
        and d.amount
    )

    assert "surtax_municipal_advance_2027" not in december
    assert december.get("surtax_regional_balance_2026", _D(0)) < regional
