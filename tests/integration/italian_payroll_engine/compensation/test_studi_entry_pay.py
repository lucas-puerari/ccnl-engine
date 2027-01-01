"""The entry pay of the Studi professionali (Art. 56, p. 40).

"un salario di ingresso pari alla retribuzione fino a due livelli
immediatamente inferiori per i primi 9 mesi dalla data di assunzione, e di un
livello per i successivi 6 mesi rispetto a quello di inquadramento [...] non è
applicabile ai lavoratori inquadrati al V livello". Levels by order: 5, 4,
4S, 3, 3S, 2, 1, Q.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_STUDI = load_ccnl("studi-professionali-confprofessioni")


@pytest.mark.census("studi-professionali-confprofessioni")
def test_a_run_pays_the_lower_level() -> None:
    """Level 3 hired January 2026, March 2026: the minimum of level 4."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="studi-professionali-confprofessioni",
                level_code="3",
                contract_type=Permanent(entry_pay=True),
                employment_period=EmploymentPeriod(date(2026, 1, 1), None),
                seniority=SeniorityFact.since(
                    date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(5)),
        )
    )
    (base,) = [
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary")
    ]
    four = _STUDI.level_by_code("4").base_salary.value_at(date(2026, 3, 1))
    assert base == four
