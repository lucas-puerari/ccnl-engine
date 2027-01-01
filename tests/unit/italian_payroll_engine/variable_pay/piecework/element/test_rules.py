"""The least piecework profit of a CCNL that states it as a monthly element.

Edilizia ANCE art. 13: at least 8% of the minimo for the levels 1 to 4, 5% for
the concottimista.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.variable_pay.piecework.element.rules import (
    profit_minimum_issue,
    with_contractual_profit,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_DAY = date(2026, 9, 30)
_CCNL = load_ccnl("edilizia-ance")
_CODE = "utile_cottimo"


def _series(value: str) -> TimeSeries:
    period = ValidityPeriod(
        valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(value)
    )
    return TimeSeries(periods=(period,))


def _chain(profit: str) -> MonthlyPayChain:
    allowances = tuple(
        (Allowance(code=code, description=code, monthly=_series(value)), Decimal(value))
        for code, value in ((_CODE, profit), ("other", "500"))
    )
    return MonthlyPayChain(
        base=Decimal(1000), seniority=Decimal(0), allowances=allowances
    )


def _amounts(chain: MonthlyPayChain) -> list[Decimal]:
    return [value for _, value in chain.allowances]


@pytest.mark.parametrize(
    ("stated", "counted"),
    [
        pytest.param("200", "80", id="over-the-least"),
        pytest.param("50", "50", id="under-the-least"),
    ],
)
def test_the_profit_counts_up_to_the_least_one(stated: str, counted: str) -> None:
    """8% of 1,000 is 80; the other allowance is left as it is."""
    chain = with_contractual_profit(_chain(stated), _CCNL, "2", None, _DAY)

    assert _amounts(chain) == [Decimal(counted), Decimal(500)]


def test_a_ccnl_without_an_element_keeps_the_chain() -> None:
    """Federmeccanica pays the profit as an event; no work rules means no clause."""
    chain = _chain("200")
    events = load_ccnl("metalmeccanico-federmeccanica")
    unruled = _CCNL.model_copy(update={"work_rules": None})

    assert with_contractual_profit(chain, events, "C3", None, _DAY) is chain
    assert with_contractual_profit(chain, unruled, "2", None, _DAY) is chain


def _ctx(stated: str | None, ccnl: CCNL = _CCNL) -> RunContext:
    elements = (
        [] if stated is None else [SimpleNamespace(code=_CODE, monthly=Decimal(stated))]
    )
    level = SimpleNamespace(code="2", base_salary=_series("1000"))
    context = SimpleNamespace(
        contract=SimpleNamespace(
            level=level, ccnl=ccnl, tctx=SimpleNamespace(competence=_DAY)
        ),
        request=SimpleNamespace(roles=None, individual_elements=elements),
    )
    return cast("RunContext", context)


def test_a_profit_under_the_least_is_noticed_with_both_amounts() -> None:
    """79.99 stated against 8% of 1,000."""
    issue = profit_minimum_issue(_ctx("79.99"))

    assert issue is not None
    assert issue.code == "piecework_below_minimum"
    assert "79.99" in issue.message
    assert "80.00" in issue.message
    assert issue.blocks is False


@pytest.mark.parametrize("stated", ["80.00", "90", None])
def test_a_profit_at_the_least_or_not_stated_is_not_noticed(
    stated: str | None,
) -> None:
    """The least one itself satisfies the clause."""
    assert profit_minimum_issue(_ctx(stated)) is None
