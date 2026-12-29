"""The ratei maturati a payslip prints are those the state records.

Commercio level 4 hired on 1 January 2026, absent from 1 to 31 August 2026,
an absence that suspends accrual.  The August payslip prints the ratei its
closing state holds (seven of the tredicesima, one of the quattordicesima
paid on 1 July), and December prints the eleven ratei the tredicesima
liquidates, also when the tredicesima is paid before the ordinary pay.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine, PeriodResult
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.run.models import RunKind
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled()
_AUGUST = AbsenceEvent(
    date(2026, 8, 1),
    Decimal(168),
    hourly_rate=Decimal(10),
    end_date=date(2026, 8, 31),
    suspends_accrual=True,
)


def _runs(payment_dates: dict[str, date] | None = None) -> dict[str, PeriodResult]:
    plan = year(
        commercio_l4(),
        periods={8: replace(RESIDENT_ALGHERO, events=(_AUGUST,))},
        payment_dates=payment_dates,
    )
    return {
        r.run.run_id: r
        for r in _ENGINE.calculate_competence_year(plan).period_results
        if r.run is not None
    }


def _printed(result: PeriodResult, kind: ExtraMonthKind) -> Decimal:
    (progress,) = (p for p in result.progressives.extra_months if p.kind is kind)
    return progress.months


def test_august_prints_the_ratei_its_state_holds() -> None:
    """Seven of the tredicesima and one of the quattordicesima, as recorded."""
    august = _runs()["2026-08-regular"]
    recorded = {
        w.kind: w.matured for w in august.closing_state.accrual.extra_month_windows
    }

    assert _printed(august, ExtraMonthKind.THIRTEENTH) == 7
    assert _printed(august, ExtraMonthKind.FOURTEENTH) == 1
    assert recorded == {ExtraMonthKind.THIRTEENTH: 7, ExtraMonthKind.FOURTEENTH: 1}


@pytest.mark.parametrize(
    "paid_on", [None, date(2026, 12, 18)], ids=["after", "before the ordinary pay"]
)
def test_december_prints_the_ratei_the_tredicesima_pays(paid_on: date | None) -> None:
    """Eleven ratei, on the payslip and in the tredicesima, in either order."""
    dates = None if paid_on is None else {"2026-12-thirteenth": paid_on}
    runs = _runs(dates)
    december = runs["2026-12-regular"]
    thirteenth = runs["2026-12-thirteenth"]
    assert thirteenth.run is not None
    assert thirteenth.run.run_kind is RunKind.THIRTEENTH

    assert _printed(december, ExtraMonthKind.THIRTEENTH) == 11
    present = _ENGINE.calculate_competence_year(year(commercio_l4()))
    (whole,) = (
        r.period_gross
        for r in present.period_results
        if r.run is not None and r.run.run_kind is RunKind.THIRTEENTH
    )
    eleven = (whole * 11 / 12).quantize(Decimal("0.01"))
    assert abs(thirteenth.period_gross - eleven) <= Decimal("0.02")
