"""CUAF exemption of the land reclamation consortia (INPS circ. 104/2023 2.c).

Consorzi di bonifica SNEBI, FPLD staff: the employer rate holds the CUAF at
0.68%, 13.60 of employer cost on a base of 2,000.00.  An exempt consortium
pays it less; one that states nothing pays it, with a missing fact.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import Permanent

_CCNL = "consorzi-di-bonifica-snebi"


def _run(exempt: bool | None) -> tuple[Decimal, frozenset[str]]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="D100",
                contract_type=Permanent(),
                category=WorkerCategory.OPERAIO,
            ),
            employer=EmployerProfile(headcount=Headcount(50), cuaf_exemption=exempt),
            facts=PeriodFacts(),
        )
    )
    employer = sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("inps_employer")),
        Decimal(0),
    )
    return employer, frozenset(i.code for i in result.issues)


def test_the_consortium_payslip_differs_by_the_cuaf_of_its_base() -> None:
    """January 2026, D100: base 1,534, CUAF 10.44; unknown stays in the trace."""
    exempt, exempt_codes = _run(True)
    liable, _ = _run(False)
    unknown, unknown_codes = _run(None)

    assert liable - exempt == Decimal("10.44")
    assert unknown == liable
    assert "cuaf_exemption_unknown" in unknown_codes
    assert "cuaf_exemption_unknown" not in exempt_codes
