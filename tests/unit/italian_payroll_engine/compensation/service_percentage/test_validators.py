"""The notices of a run that pays a worker by the service percentage."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.compensation.service_percentage.policies import (
    PercentageBasis,
)
from italian_payroll_engine.compensation.service_percentage.validators import (
    BELOW_TABLE,
    INDEMNITY_ON_TABLE,
    service_percentage_issues,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import NoticeIndemnityEvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_FIPE = load_ccnl("pubblici-esercizi-fipe-angem")
_WAITER = frozenset({"percentualista"})


def _chain(base: str) -> MonthlyPayChain:
    return MonthlyPayChain(base=Decimal(base), seniority=Decimal(0), allowances=())


def _basis(received: str | None) -> PercentageBasis:
    return PercentageBasis(
        hours=None,
        divisor=Decimal(172),
        received=None if received is None else Decimal(received),
        month=lambda chain: chain.scaled(Decimal("0.5")),
    )


def _ctx(
    basis: HourlyBasis | None,
    paid: str = "0",
    events: tuple[object, ...] = (),
    roles: frozenset[str] = _WAITER,
) -> RunContext:
    fake = SimpleNamespace(
        proration=SimpleNamespace(hourly=basis),
        chain=_chain(paid),
        regular_chain=_chain("3000"),
        contract=SimpleNamespace(ccnl=_FIPE),
        request=SimpleNamespace(roles=roles, level_code="4", events=events),
    )
    return cast("RunContext", fake)


def test_a_month_below_the_table_is_said() -> None:
    """1,499.99 against the 1,500.00 of half a month of 3,000.00."""
    issue, other = service_percentage_issues(_ctx(_basis("1499.99"), "1499.99"))

    assert other is None
    assert issue is not None
    assert (issue.code, issue.capability) == (BELOW_TABLE, "base_salary")
    assert BELOW_TABLE == "service_percentage_below_table"
    assert (issue.status, issue.fact) == (
        CalculationStatus.PROVISIONAL,
        "service_percentage_pay",
    )
    assert not issue.blocks
    assert issue.message == (
        "the service percentage and the days paid on the table come to 1499.99, "
        "less than the 1500.00 of the table pay of the level in the month: the "
        "CCNL sets no guaranteed minimum for the percentage-paid staff, the "
        "amount received is paid; check it, the days of leave and the holidays "
        "stated"
    )


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(None),
        _ctx(HourlyBasis(Decimal(1), Decimal(172))),
        _ctx(_basis(None)),
        _ctx(_basis("0")),
        _ctx(_basis("1500"), "1500"),
    ],
    ids=["monthly", "hourly", "unknown", "zero", "at-the-table"],
)
def test_no_other_month_is_said_below_the_table(ctx: RunContext) -> None:
    """Another worker, no percentage, or the table reached."""
    assert service_percentage_issues(ctx) == (None, None)


def test_the_notice_indemnity_is_said_on_the_table() -> None:
    """Art. 179 c. 3, for a waiter whose run holds the notice."""
    events = (object(), NoticeIndemnityEvent(date(2026, 6, 30)))
    _, issue = service_percentage_issues(_ctx(None, events=events))

    assert issue is not None
    assert (issue.code, issue.capability) == (INDEMNITY_ON_TABLE, "termination_notice")
    assert INDEMNITY_ON_TABLE == "service_percentage_notice_on_table"
    assert (issue.status, issue.cause) == (
        CalculationStatus.PROVISIONAL,
        IssueCause.RULE,
    )
    assert not issue.blocks
    assert issue.message == (
        "the notice indemnity of a worker paid by the service percentage is owed "
        "on the average of the last three years (art. 2121 c.c., CCNL art. 179 "
        "c. 2), which the run does not hold: it is computed on the table pay, as "
        "art. 179 c. 3 does when the average is not possible"
    )
    others = _ctx(None, events=events, roles=frozenset())
    assert service_percentage_issues(others) == (None, None)
