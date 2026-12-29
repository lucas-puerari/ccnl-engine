"""Area meccanica: monthly allowances follow the level and documented duties."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("metalmeccanico-artigianato")
@pytest.mark.parametrize(
    ("level", "roles", "code", "expected"),
    [
        ("1Q", frozenset(), "IND_QUADRI", [Decimal("70.00")]),
        (
            "1",
            frozenset({"funzioni_direttive"}),
            "IND_FUNZIONI_DIRETTIVE",
            [Decimal("50.00")],
        ),
        ("1", frozenset(), "IND_FUNZIONI_DIRETTIVE", []),
        ("1Q", frozenset({"funzioni_direttive"}), "IND_FUNZIONI_DIRETTIVE", []),
    ],
)
def test_monthly_allowances_require_the_contractual_level_and_duties(
    level: str, roles: frozenset[str], code: str, expected: list[Decimal]
) -> None:
    """The caller states funzioni direttive in roles; 1Q needs only its level."""
    employment = Employment(
        ccnl_id="metalmeccanico-artigianato",
        level_code=level,
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(date(2022, 1, 1)),
        roles=roles,
    )
    result = regular_period(ccnl_id="metalmeccanico-artigianato", employment=employment)
    amounts = [item.amount for item in result.pay_items if code in item.item_id]
    assert amounts == expected
