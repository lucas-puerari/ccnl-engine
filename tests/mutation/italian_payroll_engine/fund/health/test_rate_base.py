"""The unrounded pay a fund rate is read on: the ratei and the floor of hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.fund.health.rules import fund_rate_base
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext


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


def _whole_month(kind: RunKind, months: int) -> RunContext:
    """Build a month of 1,200.00, 50.00 of seniority and two allowances.

    Returns:
        A run after a probation of two months, with ``months`` of ratei.
    """
    edr, epa = SimpleNamespace(code="EDR"), SimpleNamespace(code="EPA")
    settlement = SimpleNamespace(
        max_fraction=Decimal(1), months=months, scale=Decimal(1)
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            run_kind=kind,
            chain=SimpleNamespace(
                base=Decimal(1200),
                seniority=Decimal(50),
                allowances=((edr, Decimal(10)), (epa, Decimal(30))),
                allowances_total=Decimal(40),
            ),
            settlements=(settlement,) if months else (),
            contract=SimpleNamespace(tctx=SimpleNamespace(competence=date(2026, 6, 1))),
            request=SimpleNamespace(
                employment_period=EmploymentPeriod(
                    date(2026, 4, 1), None, probation_until=date(2026, 5, 31)
                )
            ),
        ),
    )


def test_the_listed_pay() -> None:
    """1,280.00 less the EDR; three months after a probation, three twelfths."""
    fund = _fund("logistica-trasporto-confetra", "fasc").model_copy(
        update={"unlisted_allowances": frozenset({"EDR"})}
    )
    twelve = fund.model_copy(update={"extra_months": False})
    thirteenth, regular = RunKind.THIRTEENTH, RunKind.REGULAR

    def base(kind: RunKind, months: int, of: ContractualFund = fund) -> Decimal:
        return fund_rate_base(_whole_month(kind, months), of, ratei=True)

    assert base(thirteenth, 0) == Decimal(1280)
    assert base(regular, 0) == Decimal(3840)
    assert base(thirteenth, 3) == Decimal(1600)
    assert base(thirteenth, 3, twelve) == Decimal(1280)
