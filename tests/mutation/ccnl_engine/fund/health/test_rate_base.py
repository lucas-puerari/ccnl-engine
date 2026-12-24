"""The unrounded pay a fund rate is read on: the ratei and the floor of hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.fund.health.rules import fund_rate_base

if TYPE_CHECKING:
    from ccnl_engine.fund.health.models import ContractualFund
    from ccnl_engine.period.context.services import RunContext


def _fund(ccnl_id: str, code: str) -> ContractualFund:
    funds = load_ccnl(ccnl_id).parameters.health_funds
    return next(f for f in funds if f.code == code)


def _chain(base: str, contingenza: str) -> SimpleNamespace:
    allowance = SimpleNamespace(code="CONTINGENZA", hourly=None)
    return SimpleNamespace(
        base=Decimal(base), allowances=((allowance, Decimal(contingenza)),)
    )


def _leaving(months: int, scale: str) -> RunContext:
    """Build a last month: 1,200.00, 500.00 of contingenza, ``months`` of ratei.

    Returns:
        The run context the rate base reads.
    """
    settlement = SimpleNamespace(
        max_fraction=Decimal(1), months=months, scale=Decimal(scale)
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            chain=_chain("1200.00", "500.00"),
            settlements=(settlement,),
            proration=SimpleNamespace(hourly=None),
        ),
    )


@pytest.mark.parametrize(
    ("scale", "base"),
    [("1", "2125.00"), ("2", "2550.00")],
    ids=["same hours", "months accrued full time, left at half time"],
)
def test_the_ratei_follow_the_hours_of_the_months(scale: str, base: str) -> None:
    """EBT of the Commercio, three twelfths: 1,700.00 x (1 + 3 / 12 x scale)."""
    fund = _fund("commercio-confcommercio", "ebt").model_copy(
        update={"rate_allowances": frozenset({"CONTINGENZA"})}
    )
    assert fund.extra_months
    assert fund_rate_base(_leaving(3, scale), fund, ratei=True) == Decimal(base)


def test_a_fund_of_twelve_months_reads_no_ratei() -> None:
    """Osservatorio of the Terme, not due on the extra months: 1,700.00."""
    fund = _fund("aziende-termali-federterme", "osservatorio_nazionale_terme")
    assert not fund.extra_months
    assert fund_rate_base(_leaving(3, "1"), fund, ratei=True) == Decimal("1700.00")


def test_the_element_reads_no_ratei() -> None:
    """The element owed for an unpaid fund is of the month alone."""
    fund = _fund("commercio-confcommercio", "ebt").model_copy(
        update={"rate_allowances": frozenset({"CONTINGENZA"})}
    )
    assert fund_rate_base(_leaving(3, "1"), fund, ratei=False) == Decimal("1700.00")


def test_the_floor_reads_the_full_time_hourly_elements() -> None:
    """Sanedil, 100 hours: (1,307.31 + 516.43) / 173 x 120, nothing else."""
    ctx = SimpleNamespace(
        chain=_chain("755.67", "298.51"),
        full_time_chain=_chain("1307.31", "516.43"),
        settlements=(),
        proration=SimpleNamespace(
            hourly=SimpleNamespace(hours=Decimal(100), holiday_hours=None)
        ),
        contract=SimpleNamespace(
            ccnl=load_ccnl("edilizia-ance"),
            tctx=SimpleNamespace(competence=date(2026, 3, 1)),
        ),
    )
    base = fund_rate_base(
        cast("RunContext", ctx), _fund("edilizia-ance", "sanedil"), ratei=True
    )
    assert base == Decimal("1823.74") / 173 * 120
