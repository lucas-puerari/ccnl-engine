"""FISM art. 46: the salario di anzianità from 1 September 2025.

15 EUR a month for the levels I-IV, 20 EUR for the levels V-VIII held on 1
September 2025, on 13 payments, to the staff with two years of
uninterrupted service with the same Ente on that day.  The role
``salario_anzianita_2025_i_iv`` or ``salario_anzianita_2025_v_viii`` states
both facts; a worker hired after 1 September 2023 cannot have the two years.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import Employment, PeriodResult
from ccnl_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.knowledge.ccnl_engine.support import regular_period

_I_IV = "salario_anzianita_2025_i_iv"
_V_VIII = "salario_anzianita_2025_v_viii"


def _run(level: str, hired: date, roles: frozenset[str] | None) -> PeriodResult:
    employment = Employment(
        ccnl_id="scuole-materne-fism",
        level_code=level,
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired),
        roles=roles,
    )
    return regular_period(ccnl_id="scuole-materne-fism", employment=employment)


def _salario(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if "SALARIO_ANZIANITA" in i.item_id]


@pytest.mark.census("scuole-materne-fism")
@pytest.mark.parametrize(
    ("level", "hired", "roles", "expected"),
    [
        ("III", date(2020, 1, 1), {_I_IV}, [Decimal("15.00")]),
        ("VI", date(2023, 9, 1), {_V_VIII}, [Decimal("20.00")]),
        ("VI", date(2020, 1, 1), {_I_IV}, [Decimal("15.00")]),
        ("III", date(2020, 1, 1), {_V_VIII}, [Decimal("20.00")]),
        ("VI", date(2020, 1, 1), set(), []),
        ("VI", date(2023, 9, 2), {_V_VIII}, []),
    ],
    ids=[
        "level-iii",
        "two-years-exactly",
        "promoted-after-the-day",
        "demoted-after-the-day",
        "interrupted-or-another-ente",
        "short-of-two-years",
    ],
)
def test_the_salario_di_anzianita_by_the_level_held_on_the_day(
    level: str, hired: date, roles: set[str], expected: list[Decimal]
) -> None:
    """The role states the group of the level held on 1 September 2025."""
    assert _salario(_run(level, hired, frozenset(roles))) == expected


def test_unknown_roles_block_only_a_worker_who_can_qualify() -> None:
    """Hired by 1 September 2023 the roles matter; hired after, they do not."""
    veteran = _run("VI", date(2020, 1, 1), None)
    newcomer = _run("VI", date(2023, 9, 2), None)

    assert _salario(veteran) == []
    assert "roles_unknown" in {i.code for i in veteran.issues}
    assert _salario(newcomer) == []
    assert "roles_unknown" not in {i.code for i in newcomer.issues}
