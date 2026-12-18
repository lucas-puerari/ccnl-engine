"""A quadro of the cooperative sociali keeps the role allowances of its level.

Art. 47 (testo completo 2025, p. 86): the pay of a quadro is that of its
category and position "oltre che" the indennità di funzione.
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
from ccnl_engine.inputs import Permanent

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
