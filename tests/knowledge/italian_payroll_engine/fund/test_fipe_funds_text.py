"""Pubblici esercizi FIPE: EBT, Fondo Est and Qu.A.S. (arts. 24, 153, 186).

- art. 24: 0.40% "di paga base e contingenza, per quattordici mensilità",
  0.20% of the employer and 0.20% of the worker; an employer that does not
  pay owes "un elemento distinto della retribuzione [...] pari allo 0,60%";
- art. 186 (2024 text, p. 17): 12 EUR a month of the employer, "A
  decorrere dal 1° gennaio 2027 [...] incrementato di tre euro mensili";
  the quadri out; c. 12: 16 EUR for 14 months when the employer does not
  pay;
- both elements "rientra[no] nella retribuzione" of art. 157, the pay arts.
  159 and 160 divide by 26 and 172;
- art. 153 (renewal p. 15): Qu.A.S. for the quadri, 340 EUR a year of the
  employer, 20 more from 2025 and 20 more from 2026, and 50 of the worker.

Level IV, 1,692.69 in June 2026; Quadro A 2,462.96.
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
from italian_payroll_engine.events import AbsenceEvent, OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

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
        e.entry_id.replace(period, "").removeprefix("allowance_"): e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith((
            "ebt",
            "fondo_est",
            "quas",
            "allowance_ebt",
            "allowance_fondo_est",
        ))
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


@pytest.mark.parametrize(
    ("ccnl_id", "funds", "overtime", "absence"),
    [
        ("pubblici-esercizi-fipe-angem", {"ebt", "fondo_est"}, "127.94", "65.10"),
        ("pubblici-esercizi-fipe-angem", {"fondo_est"}, "128.70", "65.49"),
        ("pubblici-esercizi-fipe-angem", {"ebt"}, "129.15", "65.72"),
        ("pubblici-esercizi-fipe-angem", set(), "129.91", "66.11"),
        (
            "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
            {"ebt", "fondo_est"},
            "124.91",
            "63.57",
        ),
        (
            "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
            {"ebt"},
            "126.12",
            "64.18",
        ),
    ],
    ids=[
        "both-paid",
        "no-bilateral-body",
        "no-health-fund",
        "none-paid",
        "catering-paid",
        "catering-no-health-fund",
    ],
)
def test_the_elements_are_in_the_hour_and_in_the_day(
    ccnl_id: str, funds: set[str], overtime: str, absence: str
) -> None:
    """Ten hours of overtime and a day without pay in August 2026, level IV.

    Without the bilateral body 1,692.69 + 10.16 = 1,702.85: over 172, at
    130%, for ten hours 128.70; over 26, 65.49.  Without Fondo Est 1,708.69:
    129.15 and 65.72.  Without both 1,718.85: 129.91 and 66.11.  Catering
    without Fondo Est 1,652.69 + 16 = 1,668.69: 126.12 and 64.18.
    """
    result = run(
        "regular",
        8,
        ccnl=ccnl_id,
        events=(
            OvertimeEvent(date(2026, 8, 11), Decimal(10)),
            AbsenceEvent(date(2026, 8, 12), Decimal(8), working_days=1),
        ),
        employer={"contractual_funds": frozenset(funds)},
    )

    assert amount(result, "evt0") == Decimal(overtime)
    assert amount(result, "evt1") == Decimal(absence)
