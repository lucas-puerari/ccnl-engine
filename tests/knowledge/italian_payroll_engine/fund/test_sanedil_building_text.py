"""Sanedil in the other building agreements: 0.60% operai, 0.26% impiegati.

- Artigianato, text of 20 May 2025, art. 98 (PDF p. 146): 0.60% "da versare su
  un minimo di 120 ore" on minimo, contingenza, EDR and Its for the operai;
  0.26% on minimo, contingenza, EDR and premio di produzione for the impiegati.
- CONFAPI ANIEM, text of 15 April 2025, art. 90 bis (PDF pp. 149-150): the same
  shares; the 120 hours hold "anche in part time" and the share of a part-time
  impiegato is "riproporzionato".
- Cooperative, joint verbale of 18 July 2018 of industria and cooperative,
  Allegato 1 (PDF pp. 10-11): the same shares.

Level 2, March 2026, on the hours paid over 173 and on 120 at least; the INPS
solidarity is 10% of the share.  The impiegato is half of it on half time.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)

_ENGINE = PayrollEngine.bundled()
_HIRED = date(2025, 9, 1)
_CENT = Decimal("0.01")
_EDR = Decimal("10.33")
#: Minimo of March 2026, ex contingenza and EDR of level 2.
_MONTHLY = {
    "edilizia-artigianato-cna": Decimal("1280.15") + Decimal("515.27") + _EDR,
    "edilizia-pmi-confapi-aniem": Decimal("1272.94") + Decimal("517.16") + _EDR,
    "edilizia-cooperative-ancpl": Decimal("1297.72") + Decimal("516.63") + _EDR,
}
_CCNLS = [pytest.param(s, marks=pytest.mark.census(s), id=s) for s in _MONTHLY]


def _run(
    ccnl_id: str, hours: str | None = None, *, part_time: bool = False
) -> PeriodResult:
    operaio = hours is not None
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="2",
                category=(
                    WorkerCategory.OPERAIO if operaio else WorkerCategory.IMPIEGATO
                ),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                full_time_week_days=5,
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_hours=WeeklyHours(Decimal(20)) if part_time else None,
                full_time_weekly_hours=(
                    WeeklyHours(Decimal(40)) if part_time else None
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(
                ordinary_hours_worked=(
                    None if hours is None else ContributableHours(Decimal(hours))
                )
            ),
        )
    )


def _shares(result: PeriodResult) -> tuple[Decimal, Decimal]:
    paid = {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("sanedil_")
    }
    return paid["er"], paid["solidarity"]


def _expected(base: Decimal, rate: str) -> tuple[Decimal, Decimal]:
    share = (base * Decimal(rate)).quantize(_CENT, ROUND_HALF_UP)
    return share, (share / 10).quantize(_CENT, ROUND_HALF_UP)


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_the_operai_pay_on_120_hours_at_least(ccnl_id: str) -> None:
    """0.60% of the hours paid; 100 hours count as 120."""
    hour = _MONTHLY[ccnl_id] / 173
    assert _shares(_run(ccnl_id, "160")) == _expected(hour * 160, "0.0060")
    assert _shares(_run(ccnl_id, "100")) == _expected(hour * 120, "0.0060")


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_the_impiegati_pay_on_the_month(ccnl_id: str) -> None:
    """0.26% of the month, and of half the month on half time."""
    month = _MONTHLY[ccnl_id]
    assert _shares(_run(ccnl_id)) == _expected(month, "0.0026")
    assert _shares(_run(ccnl_id, part_time=True)) == _expected(month / 2, "0.0026")
