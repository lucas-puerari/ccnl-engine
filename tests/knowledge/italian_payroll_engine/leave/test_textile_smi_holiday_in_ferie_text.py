"""Renewal pp. 32-33: a holiday in ferie is paid, without prolonging ferie."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

pytestmark = pytest.mark.census("tessile-smi")


def _pay(category: WorkerCategory, days: int, *, roles: frozenset[str]) -> Decimal:
    result = run(
        12,
        LeaveTakenEvent(date(2026, 12, 7), LeaveBucket.FERIE, Decimal(days)),
        ccnl="tessile-smi",
        level="3",
        hired=date(2026, 1, 1),
        category=category,
        roles=roles,
        funds=frozenset(),
    )
    return sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("further_holiday_")
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("category", "roles"),
    [
        (WorkerCategory.OPERAIO, frozenset()),
        (WorkerCategory.IMPIEGATO, frozenset()),
        (WorkerCategory.IMPIEGATO, frozenset({"intermedio"})),
    ],
)
def test_holiday_paid_in_leave_without_extending_it(
    category: WorkerCategory, roles: frozenset[str]
) -> None:
    """a7 R 33: 7-8 December is two leave days, 8th pays 1853.17/26 = 71.28.

    One day ends on 7 December: no *additional* quota. The 8th does not
    extend two days to the 9th. December 26 already adds EUR 71.28 in the
    no-leave baseline; ordinary monthly salary already pays the leave.
    """
    assert _pay(category, 1, roles=roles) == Decimal(0)
    assert _pay(category, 2, roles=roles) == Decimal("71.28")


@pytest.mark.parametrize(
    ("subsector", "quota"),
    [
        ("abbigliamento", "71.28"),
        ("retail_distribution", "0"),
        ("cotone_e_lino", "0"),
        ("fotoincisione", "0"),
        ("lana", "0"),
        ("reti_da_pesca", "0"),
        ("seta", "0"),
        ("tessili_vari", "0"),
        ("tintoria_e_finitura", "0"),
    ],
)
def test_august_holiday_in_leave_follows_reduction_hours(
    subsector: str, quota: str
) -> None:
    """a7 T 50: 14-15 August, 1853.17/26 = 71.28 in abbigliamento.

    For the sectors art. 33 does not name the same 71.28 is paid with reduction
    hours, not again in August. A Saturday holiday is counted once, not twice
    in ferie.
    """
    result = run(
        8,
        LeaveTakenEvent(date(2026, 8, 14), LeaveBucket.FERIE, Decimal(2)),
        ccnl="tessile-smi",
        level="3",
        hired=date(2026, 1, 1),
        category=WorkerCategory.OPERAIO,
        roles=frozenset(),
        funds=frozenset(),
        subsector=subsector,
    )
    paid = sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("sunday_holiday_")
        ),
        Decimal(0),
    )
    assert paid == Decimal(quota)
