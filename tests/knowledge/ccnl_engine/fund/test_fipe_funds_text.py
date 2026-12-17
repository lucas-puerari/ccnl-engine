"""Pubblici esercizi FIPE: EBT, Fondo Est and Qu.A.S. (arts. 24, 153, 186).

- art. 24: 0.40% "di paga base e contingenza, per quattordici mensilità",
  0.20% of the employer and 0.20% of the worker; an employer that does not
  pay owes "un elemento distinto della retribuzione [...] pari allo 0,60%";
- art. 186 (2024 text, p. 17): 12 EUR a month of the employer, "A
  decorrere dal 1° gennaio 2027 [...] incrementato di tre euro mensili";
  the quadri out; c. 12: 16 EUR for 14 months when the employer does not
  pay;
- art. 153 (renewal p. 15): Qu.A.S. for the quadri, 340 EUR a year of the
  employer, 20 more from 2025 and 20 more from 2026, and 50 of the worker.

Level IV, 1,692.69 in June 2026; Quadro A 2,462.96.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)


def _funds(month: date, level: str, funds: frozenset[str]) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(month.year, month.month),
            payment_date=month.replace(day=27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
        )
    )
    period = f"_{month:%Y-%m}-regular"
    return {
        e.entry_id.replace(period, ""): e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith(("ebt", "fondo_est", "quas"))
    }


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("month", "fondo_est"),
    [(date(2026, 6, 1), Decimal("12.00")), (date(2027, 1, 1), Decimal("15.00"))],
    ids=["2026", "2027"],
)
def test_the_ebt_and_the_fondo_est(month: date, fondo_est: Decimal) -> None:
    """0.20% each of the pay, 12 then 15 EUR of the employer."""
    funds = _funds(month, "4", frozenset({"ebt", "fondo_est"}))

    assert funds["ebt_er"] == funds["ebt_emp"] == Decimal("3.39")
    assert funds["fondo_est_er"] == fondo_est


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_elements_of_an_employer_that_does_not_pay() -> None:
    """0.60% of the pay for the EBT, 16 EUR for the Fondo Est."""
    funds = _funds(date(2026, 6, 1), "4", frozenset())

    assert funds == {
        "ebt_element": Decimal("10.16"),
        "fondo_est_element": Decimal("16.00"),
    }


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_quas_of_the_quadri() -> None:
    """380 EUR a year of the employer in 2026, 50 of the worker; no Fondo Est."""
    funds = _funds(date(2026, 6, 1), "Qa", frozenset({"ebt", "fondo_est", "quas"}))

    assert funds["quas_er"] == Decimal("31.67")
    assert funds["quas_emp"] == Decimal("4.17")
    assert funds["ebt_er"] == Decimal("4.93")
    assert not any(code.startswith("fondo_est") for code in funds)
