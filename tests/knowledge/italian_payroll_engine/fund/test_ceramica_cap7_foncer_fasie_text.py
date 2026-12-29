"""Ceramica sanitaria, Capitolo VII: Foncer, FASIE and ferie.

Renewal of 16 November 2016, definitive extract of 12 June 2017: Foncer
"1,4% a carico del lavoratore; 1,7% a carico dell'impresa", "1,8%" from 1
July 2019, and "la quota dello 0,2% a carico dell'impresa" (p. 28); the
renewals of 2020 and 2024 add 0.1% in 2022, 0.1% in 2023 and 0.15% in 2027
(p. 6 each).  On the pay counted for the TFR, level C1: March 2026, 1885.78
+ IPO 260.32 = 2146.10 at 2.2%, 47.21, and 1.4%, 30.05; January 2027, with
the first increment of 12.91, 2213.52 at 2.35%, 52.02, and 30.99.

FASIE (pp. 9-10), voluntary: "euro 140,00 a carico dell'azienda; euro
140,00 a carico del lavoratore" a year, recovered "in dodici rate mensili":
11.67 each a month, with the 10% solidarity contribution, 1.17.

Ferie, Capitolo VII art. 36 (CCNL 2014 p. 103, repeated in 2017): "fino a 10
anni: 4 settimane; oltre i 10 anni: 5 settimane".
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
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment

pytestmark = pytest.mark.census("ceramica-sanitaria-stoviglieria-confindustria")

_ID = "ceramica-sanitaria-stoviglieria-confindustria"
_HIRED = date(2025, 1, 1)


def _run(year: int, month: int, opt_ins: frozenset[str]) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code="C1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=PensionFundEnrolment(
                    fund_code="FONCER",
                    employee_rate=Decimal("0.014"),
                    tfr_to_fund=True,
                ),
                fund_opt_ins=opt_ins,
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(),
        )
    )


def _posted(result: PeriodResult, prefix: str) -> dict[str, Decimal]:
    return {
        e.entry_id.rsplit("_", 1)[-1]: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith(prefix)
    }


@pytest.mark.parametrize(
    ("year", "month", "employer", "employee"),
    [(2026, 3, "47.21", "30.05"), (2027, 1, "52.02", "30.99")],
    ids=["march-2026", "january-2027"],
)
def test_foncer_on_the_tfr_pay(
    year: int, month: int, employer: str, employee: str
) -> None:
    """2.2%, then 2.35% from 2027, from the employer; 1.4% from the worker."""
    posted = {
        e.entry_id.rsplit("_", 1)[0]: e.amount
        for e in _run(year, month, frozenset()).ledger_entries
        if e.entry_id.startswith("pension_fund_")
    }
    assert posted == {
        "pension_fund_employer": Decimal(employer),
        "pension_fund_employee": Decimal(employee),
    }


@pytest.mark.parametrize(
    ("opt_ins", "expected"),
    [
        (
            frozenset({"fasie"}),
            {"er": "11.67", "emp": "11.67", "solidarity": "1.17"},
        ),
        (frozenset(), {}),
    ],
    ids=["joined", "not-joined"],
)
def test_fasie_only_for_the_worker_who_joins(
    opt_ins: frozenset[str], expected: dict[str, str]
) -> None:
    """140 + 140 euro a year, a twelfth a month."""
    posted = _posted(_run(2026, 3, opt_ins), "fasie_")
    assert posted == {k: Decimal(v) for k, v in expected.items()}


@pytest.mark.parametrize(("months", "days"), [(0, 20), (119, 20), (120, 25)])
def test_four_weeks_then_five_beyond_ten_years(months: int, days: int) -> None:
    """Capitolo VII art. 36."""
    work = load_ccnl(_ID).work_rules
    assert work is not None
    assert work.leave_rules is not None
    assert work.leave_rules.annual_days(months, date(2026, 3, 1)) == Decimal(days)
