"""A quadro of the cooperative sociali keeps the role allowances of its level.

Art. 47 (testo completo 2025, p. 86): the pay of a quadro is that of its
category and position "oltre che" the indennità di funzione.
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
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

_ENGINE = PayrollEngine.bundled()


def _allowances(level: str, roles: frozenset[str]) -> dict[str, Decimal]:
    result = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id="cooperative-sociali",
                level_code=level,
                contract_type=Permanent(),
                roles=roles,
            ),
            employer=EmployerProfile(headcount=Headcount(30)),
        )
    )
    return {
        item.item_id.split("_2026")[0]: item.amount
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning"
    }


@pytest.mark.census("cooperative-sociali")
@pytest.mark.parametrize(
    ("level", "role", "function", "professional"),
    [
        ("E2Q", "medico", "77.47", "258.23"),
        ("F1Q", "medico", "154.94", "258.23"),
        ("F2Q", "direttore", "232.41", "232.41"),
    ],
)
def test_a_quadro_with_a_role_takes_both_allowances(
    level: str, role: str, function: str, professional: str
) -> None:
    """Function allowance (Art. 47 E) plus the professional one (Art. 78)."""
    paid = _allowances(level, frozenset({role}))
    assert sorted(paid.values()) == sorted([Decimal(function), Decimal(professional)])


def test_a_quadro_without_a_role_takes_the_function_allowance_only() -> None:
    """The role allowances are paid only for a stated role."""
    assert list(_allowances("E2Q", frozenset()).values()) == [Decimal("77.47")]


@pytest.mark.census("cooperative-sociali")
@pytest.mark.parametrize(
    ("run", "share"),
    [
        (PayrollRun.thirteenth(2026, 12), "77.47"),
        (PayrollRun.fourteenth(2026, 6), "38.74"),
    ],
    ids=["thirteenth", "fourteenth"],
)
def test_the_function_allowance_is_in_the_extra_months_and_in_the_tfr(
    run: PayrollRun, share: str
) -> None:
    """Art. 47 (p. 87): "per tutte le mensilità [...] ai fini del calcolo del TFR".

    The quota of the TFR grows by the share over 13.5, less 0.50% of it.
    """
    alone, quadro = (
        _ENGINE.calculate_period(
            PeriodInput(
                run=run,
                payment_date=date(2026, run.month, 27),
                employment=Employment(
                    ccnl_id="cooperative-sociali",
                    level_code="E2",
                    category=category,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(date(2023, 9, 1), None),
                    roles=frozenset(),
                ),
                employer=EmployerProfile(headcount=Headcount(30)),
                opening_state=fresh_tax_year(2026),
            )
        )
        for category in (WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO)
    )
    paid = Decimal(share)

    assert quadro.period_gross - alone.period_gross == paid
    assert abs(
        tfr_quota(quadro)
        - tfr_quota(alone)
        - paid * (1 / Decimal("13.5") - Decimal("0.005"))
    ) <= Decimal("0.01")
