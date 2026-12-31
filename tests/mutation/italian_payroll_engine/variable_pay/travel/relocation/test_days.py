"""The days of diaria a transfer pays to some levels, whatever the event's.

Commercio, Protocollo operatori di vendita art. 10: 10 days of the worker's
diaria without dependants living with them, 20 and one a dependent child
with a family.  The event below asks two days.
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from italian_payroll_engine.variable_pay.travel.relocation.rules import relocated
from italian_payroll_engine.working_time.travel.relocation.models import RelocationDays
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_daily_share import (
    _trip,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms

_CLAUSE = RelocationDays(levels=("OV1",), alone=10, family=20, per_child=1)


def _terms(
    level: str = "OV1",
    clause: RelocationDays | None = _CLAUSE,
    *,
    hourly: bool = True,
    resolved: bool = True,
) -> TravelTerms:
    rules = (
        SimpleNamespace(
            relocation_days=clause, relocation_share=None, relocation_months=None
        )
        if resolved
        else None
    )
    return cast(
        "TravelTerms",
        SimpleNamespace(
            resolved=lambda _day: rules,
            hourly=SimpleNamespace(level_code=level) if hourly else None,
        ),
    )


@pytest.mark.parametrize(
    ("changes", "days"),
    [
        ({}, 10),
        ({"dependants": 1}, 20),
        ({"dependent_children": 2}, 22),
        ({"dependants": 1, "dependent_children": 2}, 22),
    ],
    ids=["alone", "spouse", "two-children", "family"],
)
def test_the_clause_sets_the_days(changes: dict[str, object], days: int) -> None:
    """The clause's days replace the event's, and the family leaves the event."""
    moved = relocated(_trip(relocation=True, **changes), _terms())

    assert (moved.days, moved.dependants, moved.dependent_children) == (days, 0, 0)


@pytest.mark.parametrize(
    ("relocation", "terms"),
    [
        (False, _terms()),
        (True, None),
        (True, _terms(hourly=False)),
        (True, _terms(resolved=False)),
        (True, _terms(clause=None)),
        (True, _terms(level="OV2")),
    ],
    ids=["trasferta", "no-terms", "no-level", "no-rules", "no-clause", "other-level"],
)
def test_the_event_is_kept(*, relocation: bool, terms: TravelTerms | None) -> None:
    """Outside the clause the event keeps its days and family."""
    event = _trip(relocation=relocation, dependants=1 if relocation else 0)

    assert relocated(event, terms) is event


def test_an_operatore_is_paid_the_days_of_the_clause() -> None:
    """OV1 with a family and two children: 22 days of a diaria of 60."""
    result = _run(
        _trip(
            relocation=True,
            daily_amount=Decimal(60),
            dependants=1,
            dependent_children=2,
        ),
        ccnl=("commercio-confcommercio", "OV1"),
    )
    (item,) = (i for i in result.pay_items if isinstance(i, TravelAllowanceItem))

    assert (item.quantity, item.amount, item.exempt_amount) == (
        Decimal(22),
        Decimal("1320.00"),
        Decimal("660.00"),
    )
