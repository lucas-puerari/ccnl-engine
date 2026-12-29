"""CO.VE.L.CO. of the Pubblici esercizi FIPE, against the 2018 text.

- Art. 40 (PDF p. 51): "Il contributo di cui all'articolo 38 dovrà essere
  calcolato mediante l'applicazione sulle retribuzioni corrisposte ai
  lavoratori dipendenti" and "l'aliquota a carico dei lavoratori e di
  pertinenza delle Organizzazioni Sindacali dei lavoratori stipulanti è
  fissata nella misura dello 0,10 per cento." The employer share is
  "compresa nei contributi integrativi ASCOM", outside the payroll.
- Art. 41 (PDF p. 51): withheld from every worker "ad eccezione di quelli
  che manifestino la loro contraria volontà a mezzo di singola dichiarazione
  scritta". The employer names ``covelco`` for a worker who did not refuse.

Level 4 in June 2026: 1,692.69 of pay and the 16.00 of an employer that does
not pay Fondo Est (art. 186 c. 12 of 2024: it "rientra nella retribuzione"),
1,708.69 x 0.10% = 1.71 withheld, on the fourteenth too.  An employer that
pays Fondo Est: 1.69.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)


def _covelco(run: PayrollRun, funds: frozenset[str]) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
        )
    )
    return {
        e.entry_id: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("covelco_")
    }


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("run", "entry"),
    [
        (PayrollRun.regular(2026, 6), "covelco_2026-06-regular_emp"),
        (PayrollRun.fourteenth(2026, 6), "covelco_2026-06-fourteenth_emp"),
    ],
    ids=["june", "fourteenth"],
)
def test_the_worker_pays_a_tenth_of_a_percent(run: PayrollRun, entry: str) -> None:
    """0.10% of the pay of the run, the extra months included."""
    without_est = frozenset({"covelco", "ebt"})

    assert _covelco(run, without_est) == {entry: Decimal("1.71")}
    assert _covelco(run, without_est | {"fondo_est"}) == {entry: Decimal("1.69")}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_worker_who_refused_pays_nothing() -> None:
    """Art. 41: the written refusal leaves the fund out."""
    assert _covelco(PayrollRun.regular(2026, 6), frozenset({"ebt"})) == {}
