"""The unrounded pay a fund rate is read on: the ratei and the floor of hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock, call

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.fund.health import rules
from italian_payroll_engine.fund.health.rules import (
    _fund_minimum,
    _opted_in,
    fund_rate_base,
)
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


def test_the_floor_reads_the_full_time_hourly_elements(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Sanedil, 100 hours: (1,307.31 + 516.43) / 173 x 120, nothing else."""
    ccnl = load_ccnl("edilizia-ance")
    day = date(2026, 3, 1)
    level = ccnl.levels[0]
    roles = frozenset({"shift"})
    profit = Mock(side_effect=lambda chain, *_: chain)
    minimum = Mock(wraps=_fund_minimum)
    monkeypatch.setattr(rules, "with_contractual_profit", profit)
    monkeypatch.setattr(rules, "_fund_minimum", minimum)
    ctx = SimpleNamespace(
        chain=_chain("755.67", "298.51"),
        full_time_chain=_chain("1307.31", "516.43"),
        settlements=(),
        proration=SimpleNamespace(
            hourly=SimpleNamespace(hours=Decimal(100), holiday_hours=None)
        ),
        contract=SimpleNamespace(
            ccnl=ccnl, level=level, tctx=SimpleNamespace(competence=day)
        ),
        request=SimpleNamespace(roles=roles),
    )
    fund = _fund("edilizia-ance", "sanedil").model_copy(
        update={"rate_individual": True}
    )
    base = fund_rate_base(cast("RunContext", ctx), fund, ratei=True)
    assert base == Decimal("1823.74") / 173 * 120
    assert minimum.call_args_list == [
        call(ctx, fund, Decimal("755.67")),
        call(ctx, fund, Decimal("1307.31")),
    ]
    assert profit.call_args_list == [
        call(ctx.chain, ccnl, level.code, roles, day),
        call(ctx.full_time_chain, ccnl, level.code, roles, day),
    ]


@pytest.mark.parametrize(
    ("day", "expected"),
    [(date(2027, 12, 31), "1014.175"), (date(2028, 1, 1), "819.23")],
)
def test_frozen_minimum_keeps_paid_fraction_and_current_allowances(
    day: date, expected: str
) -> None:
    """Half of level 3's minimum, with half the current contingenza."""
    ccnl = load_ccnl("edilizia-cooperative-ancpl")
    fund = _fund(ccnl.meta.ccnl_id, "fondo_incentivo_occupazione")
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                level=next(level for level in ccnl.levels if level.code == "3"),
                tctx=SimpleNamespace(competence=day),
            ),
            chain=_chain("754.405", "259.77"),
            proration=SimpleNamespace(hourly=None),
        ),
    )
    # Current minimum 1508.81, frozen 1118.92, both on half the paid hours.
    assert _fund_minimum(ctx, fund, ctx.chain.base) == Decimal(expected) - Decimal(
        "259.77"
    )
    assert fund_rate_base(ctx, fund, ratei=True) == Decimal(expected)


def test_frozen_minimum_without_a_current_minimum() -> None:
    """A zero reference denominator leaves the paid amount unchanged."""
    fund = _fund("edilizia-cooperative-ancpl", "fondo_incentivo_occupazione")
    frozen = fund.frozen_minimum
    assert frozen is not None
    assert frozen.paid_amount(date(2028, 1, 1), "3", Decimal(0), Decimal(9)) == 9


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


def test_monthly_pay_includes_supplements_paid_by_the_hour(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """€1,200 + €50 + €40 + €25 of hourly supplements gives €1,315."""
    monkeypatch.setattr(
        rules, "run_percentages", lambda _: (SimpleNamespace(amount=Decimal(25)),)
    )
    fund = _fund("logistica-trasporto-confetra", "fasc").model_copy(
        update={"rate_base": "monthly_pay"}
    )
    assert fund_rate_base(
        _whole_month(RunKind.REGULAR, 0), fund, ratei=False
    ) == Decimal(1315)


def test_an_unstated_choice_keeps_a_default_opt_in_fund() -> None:
    """On the first choice day, this fund retains workers by default."""
    fund = _fund("alimentari-federalimentare", "fasa").model_copy(
        update={"default_opt_in": True}
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(fund_opt_ins=None),
            contract=SimpleNamespace(tctx=SimpleNamespace(competence=date(2029, 6, 1))),
        ),
    )
    assert _opted_in(fund, ctx) is True
