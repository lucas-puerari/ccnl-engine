"""The diaria of a transfer: the family's diarie and art. 51 c. 7 TUIR.

Commercio level 4, March 2026: the art. 183 diaria with a night away is
137.05.  Art. 186 b) 4 pays it for the worker and each dependant, three
fifths (82.23) for each dependent child.  Art. 51 c. 7 TUIR leaves half of
a transfer allowance out of the income, up to 1,549.37 a year in Italy and
4,648.11 abroad.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.relocation.rules import (
    _months_paid,
    relocation_assessment,
)
from italian_payroll_engine.working_time.travel.relocation.models import (
    RelocationMonths,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_daily_share import (
    _trip,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_COMMERCIO = ("commercio-confcommercio", "4")


def _move(result: PeriodResult) -> tuple[TravelAllowanceItem, str, Decimal]:
    (item,) = (i for i in result.pay_items if isinstance(i, TravelAllowanceItem))
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance"
        and d.reason_code != "caller_supplied_amount"
    )
    daily = decision.inputs["daily_amount"]
    assert isinstance(daily, Decimal)
    return item, decision.reason_code, daily


@pytest.mark.parametrize(
    ("changes", "daily", "gross", "exempt"),
    [
        ({}, "137.05", "274.10", "137.05"),
        ({"dependants": 1}, "274.10", "548.20", "274.10"),
        ({"dependent_children": 1}, "219.28", "438.56", "219.28"),
        ({"dependants": 1, "dependent_children": 2}, "438.56", "877.12", "438.56"),
        ({"overnight": False, "dependent_children": 1}, "146.19", "292.38", "146.19"),
    ],
    ids=["alone", "spouse", "child", "family", "no-night"],
)
def test_the_family_diarie_half_exempt(
    changes: dict[str, object], daily: str, gross: str, exempt: str
) -> None:
    """One diaria a person, 3/5 a child, half of the total exempt."""
    item, reason, paid = _move(_run(_trip(relocation=True, **changes), ccnl=_COMMERCIO))

    assert (paid, item.amount, item.exempt_amount) == (
        Decimal(daily),
        Decimal(gross),
        Decimal(exempt),
    )
    assert item.taxable_amount == item.amount - item.exempt_amount
    assert reason == "relocation_within_cap"


@pytest.mark.parametrize(
    ("changes", "exempt", "reason"),
    [
        ({"days": 15, "dependants": 1}, "1549.37", "relocation_above_cap"),
        (
            {"days": 15, "dependants": 1, "abroad": True},
            "2055.75",
            "relocation_within_cap",
        ),
        ({"relocation_exempt_used": Decimal(1500)}, "49.37", "relocation_above_cap"),
        (
            {"relocation_exempt_used": Decimal("1549.37")},
            "0.00",
            "relocation_above_cap",
        ),
        ({"relocation_exempt_used": Decimal(2000)}, "0.00", "relocation_above_cap"),
    ],
    ids=["italy-cap", "abroad", "used", "used-up", "beyond"],
)
def test_the_yearly_total(changes: dict[str, object], exempt: str, reason: str) -> None:
    """The exempt half stops at the yearly total left for the transfer."""
    item, got, _ = _move(_run(_trip(relocation=True, **changes), ccnl=_COMMERCIO))

    assert item.exempt_amount == Decimal(exempt)
    assert got == reason


def test_a_trasferta_keeps_the_daily_cap() -> None:
    """Without the flag the diaria is a trasferta: 46.48 a day exempt."""
    item, reason, _ = _move(_run(_trip(), ccnl=_COMMERCIO))

    assert item.exempt_amount == Decimal("92.96")
    assert reason == "above_cap"


def test_a_ccnl_without_a_family_diaria_rejects_dependants() -> None:
    """Federmeccanica states no diaria for the family of a transfer."""
    event = _trip(relocation=True, dependants=1, daily_amount=Decimal(60))
    with pytest.raises(MissingRuleError, match="for the family"):
        _run(event)


def test_a_tax_year_without_the_transfer_exemption_is_missing() -> None:
    """Without the art. 51 c. 7 TUIR record a transfer cannot be taxed."""
    rules = load_variable_pay_rules(2026).travel_allowance.model_copy(
        update={"relocation": None}
    )
    event = _trip(relocation=True)
    with pytest.raises(MissingRuleError, match="exempt part of a transfer"):
        relocation_assessment(event, rules, 2026, Decimal(60), None)


def test_a_caller_amount_alone_is_half_exempt() -> None:
    """A stated diaria without dependants needs no CCNL family rule."""
    item, _, _ = _move(_run(_trip(relocation=True, daily_amount=Decimal(60))))

    assert (item.amount, item.exempt_amount) == (Decimal("120.00"), Decimal("60.00"))


@pytest.mark.parametrize(
    "changes",
    [
        {"dependants": 1},
        {"dependent_children": 1},
        {"relocation_exempt_used": Decimal(1)},
    ],
    ids=["dependants", "children", "used"],
)
def test_family_facts_need_a_transfer(changes: dict[str, object]) -> None:
    """The family and the used exemption belong to a transfer only."""
    with pytest.raises(InvalidInputError, match="facts of a transfer"):
        _trip(**changes)


@pytest.mark.parametrize(
    "changes",
    [
        {"relocation": True, "dependants": -1},
        {"relocation": True, "dependent_children": 21},
        {"relocation": True, "relocation_exempt_used": Decimal(-1)},
        {"relocation": "yes"},
    ],
    ids=["negative", "too-many", "negative-used", "not-bool"],
)
def test_invalid_transfer_facts(changes: dict[str, object]) -> None:
    """Counts within 0-20, the used exemption not negative, a bool flag."""
    with pytest.raises(InvalidInputError):
        _trip(**changes)


@pytest.mark.parametrize(
    ("counted", "amount"), [(True, "600.00"), (False, "500.00")], ids=["in", "out"]
)
def test_the_superminimo_in_the_months_of_a_transfer(
    counted: bool, amount: str
) -> None:
    """Half of 1,000 a month, with 200 of superminimo where the clause counts it."""
    clause = RelocationMonths(
        family=Decimal(1),
        alone=Decimal("0.5"),
        lodged_share=Decimal("0.5"),
        superminimi=counted,
    )
    terms = TravelTerms(None, "x", monthly_pay=Decimal(1000), superminimi=Decimal(200))
    event = _trip(relocation=True)

    assert _months_paid(event, clause, terms).daily_amount == Decimal(amount)
