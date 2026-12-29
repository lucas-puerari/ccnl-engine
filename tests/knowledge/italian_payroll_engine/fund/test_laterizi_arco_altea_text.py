"""Laterizi art. 55: ARCO and ALTEA (CCNL 2020 pp. 66-67, renewal 2025 p. 12).

ARCO, on "minimo tabellare, contingenza, EDR e indennità funzione quadri":
employer 1.80% from July 2020, "dell'1,90%" from 1 July 2026; the worker
1.50%.  Level C, March 2026: (1484.23 + 517.52 + 10.33) = 2012.08, so 36.22
and 30.18; July 2026: 2067.08, so 39.27 and 31.01.

ALTEA, for "i lavoratori che decidano di aderire": 3 euro from the worker,
12 from the employer from 1 January 2026; the employer's share carries the
10% INPS solidarity contribution, 1.20.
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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment

pytestmark = pytest.mark.census("laterizi-industria-f021")

_HIRED = date(2020, 1, 1)


def _run(month: int, opt_ins: frozenset[str]) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="laterizi-industria-f021",
                level_code="C",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=PensionFundEnrolment(
                    fund_code="ARCO",
                    employee_rate=Decimal("0.015"),
                    tfr_to_fund=True,
                ),
                fund_opt_ins=opt_ins,
            ),
            employer=EmployerProfile(
                headcount=Headcount(10), contractual_funds=frozenset({"altea"})
            ),
            facts=PeriodFacts(),
        )
    )


@pytest.mark.parametrize(
    ("month", "employer", "employee"),
    [(3, "36.22", "30.18"), (7, "39.27", "31.01")],
    ids=["march-2026", "july-2026"],
)
def test_arco_on_the_minimum_contingenza_and_edr(
    month: int, employer: str, employee: str
) -> None:
    """1.80% then 1.90% from the employer, 1.50% from the worker."""
    posted = {
        e.entry_id.rsplit("_", 1)[0]: e.amount
        for e in _run(month, frozenset()).ledger_entries
        if e.entry_id.startswith("pension_fund_")
    }
    assert posted == {
        "pension_fund_employer": Decimal(employer),
        "pension_fund_employee": Decimal(employee),
    }


@pytest.mark.parametrize(
    ("opt_ins", "expected"),
    [
        (frozenset({"altea"}), {"er": "12.00", "solidarity": "1.20", "emp": "3.00"}),
        (frozenset(), {}),
    ],
    ids=["joined", "not-joined"],
)
def test_altea_only_for_the_worker_who_joins(
    opt_ins: frozenset[str], expected: dict[str, str]
) -> None:
    """12 euro and its 10% solidarity from the employer, 3 from the worker who joins."""
    items = {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in _run(3, opt_ins).pay_items
        if i.item_id.startswith("altea_")
    }
    assert items == {k: Decimal(v) for k, v in expected.items()}
