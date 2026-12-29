"""Cemento arts. 29 B and 44 (CCNL 2025, PDF pp. 105 and 135): the quadri.

Art. 29 B punto 7: "a decorrere dalla data di attribuzione della qualifica di
quadro, ai lavoratori interessati, in aggiunta al trattamento economico
previsto per il terzo livello dell'area direttiva, viene corrisposta una
indennità di funzione", 41,32 a month (art. 44).  The quadri are some of the
AD3 workers (punto 2): the allowance is paid with the role 'quadro' only.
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
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("cemento-calce-gesso-industria")

_HIRED = date(2025, 1, 1)


def _run(roles: frozenset[str] | None) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="cemento-calce-gesso-industria",
                level_code="AD3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=roles,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )


def _allowance(result: PeriodResult) -> list[Decimal]:
    return [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("allowance_INDENNITA_FUNZIONE")
    ]


@pytest.mark.parametrize(
    ("roles", "paid"),
    [(frozenset({"quadro"}), ["41.32"]), (frozenset(), [])],
    ids=["quadro", "not-quadro"],
)
def test_only_the_quadri_take_the_allowance(
    roles: frozenset[str], paid: list[str]
) -> None:
    """41.32 for a quadro, none for another AD3 worker."""
    assert _allowance(_run(roles)) == [Decimal(p) for p in paid]


def test_unstated_roles_pay_none_with_a_notice() -> None:
    """Roles unknown: no allowance, and the run says so."""
    result = _run(None)
    assert _allowance(result) == []
    assert "roles_unknown" in {issue.code for issue in result.issues}
