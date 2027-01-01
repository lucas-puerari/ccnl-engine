"""The employee rate run_contributions projects for the IRPEF.

The ordinary rate of the sector, read for the contract and category of the
run, plus the public end-of-service, credit, life insurance and ENAM rates
and the solidarity and occupational fund shares: each adds to the rate.
The domestic flat contributions are read for the contract of the run.
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

from italian_payroll_engine.contribution import services
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.contribution.special_fund.services import FundContributions

if TYPE_CHECKING:
    import pytest

    from italian_payroll_engine.amount.types import _AmountsInput

_BREAKDOWN = ContributionBreakdown(Decimal(0), Decimal(0), ())
_CONTRACT = object()
_CATEGORY = object()


def _with(rate: str) -> Any:  # noqa: ANN401
    return lambda _inp, breakdown, *_: (breakdown, Decimal(rate))


def test_every_rate_adds_up(monkeypatch: pytest.MonkeyPatch) -> None:
    """The previous 0.1549 plus 0.064 occupational share projects 0.2189.

    The credit reads the IVS base, 7, plus the uplift of the special fund, 7 + 3,
    and the 30 of pay a leave took off.
    """
    seen: list[tuple[object, object]] = []
    credit_bases: list[object] = []

    def credit(_inp: object, breakdown: object, base: object) -> object:
        credit_bases.append(base)
        return breakdown, Decimal("0.002")

    def rates(_rules: object, contract: object, category: object) -> Any:  # noqa: ANN401
        seen.append((contract, category))
        return SimpleNamespace(employee_rate=Decimal("0.0919"))

    monkeypatch.setattr(services, "_raised", lambda _inp, base: base)
    monkeypatch.setattr(services, "_ordinary_breakdown", lambda *_: _BREAKDOWN)
    monkeypatch.setattr(services, "with_end_of_service", lambda _inp, b: b)
    monkeypatch.setattr(services, "with_minor_ceiling", lambda _inp, b, _base: b)
    monkeypatch.setattr(services, "ivs_employer_base", lambda _b: Decimal(7))
    monkeypatch.setattr(
        services, "end_of_service_employee_rate", lambda _i: Decimal("0.001")
    )
    monkeypatch.setattr(
        services,
        "with_fund_contributions",
        lambda _i, b, base: FundContributions(b, base + 3, Decimal("0.032")),
    )
    monkeypatch.setattr(services, "with_public_credit", credit)
    monkeypatch.setattr(services, "with_life_insurance", _with("0.004"))
    monkeypatch.setattr(services, "with_enam", _with("0.008"))
    monkeypatch.setattr(services, "with_solidarity_fund", _with("0.016"))
    monkeypatch.setattr(services, "with_occupational_fund", _with("0.064"))
    monkeypatch.setattr(services, "with_sick_pay_supplement", lambda _i, b, _base: b)
    monkeypatch.setattr(services, "resolve_rates", rates)
    inp = SimpleNamespace(
        rules=SimpleNamespace(inps=object()),
        monthly_gross=Decimal(1000),
        event_inps_base=Decimal(0),
        event_figurative_pay=Decimal(30),
        contract_type=_CONTRACT,
        category=_CATEGORY,
        occupational_fund=None,
    )
    _, employee = services.run_contributions(cast("_AmountsInput", inp))
    assert employee == Decimal("0.2189")
    assert credit_bases == [Decimal(47)]
    assert seen == [(_CONTRACT, _CATEGORY)]


def test_the_ceiling_nets_the_ordinary_breakdown(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The FPLS ceiling reads the ordinary breakdown and the raised base."""
    netted = ContributionBreakdown(Decimal(1), Decimal(2), ())
    seen: list[tuple[object, object, object]] = []

    def ceiling(inp: object, breakdown: object, base: object) -> ContributionBreakdown:
        seen.append((inp, breakdown, base))
        return netted

    ended: list[object] = []

    def end_of_service(_inp: object, breakdown: object) -> object:
        ended.append(breakdown)
        return breakdown

    monkeypatch.setattr(services, "_raised", lambda _inp, base: base + 1)
    monkeypatch.setattr(services, "_ordinary_breakdown", lambda *_: _BREAKDOWN)
    monkeypatch.setattr(services, "with_minor_ceiling", ceiling)
    monkeypatch.setattr(services, "with_end_of_service", end_of_service)
    monkeypatch.setattr(services, "ivs_employer_base", lambda _b: Decimal(0))
    monkeypatch.setattr(services, "end_of_service_employee_rate", lambda _i: Decimal(0))
    for name in (
        "with_public_credit",
        "with_life_insurance",
        "with_enam",
        "with_solidarity_fund",
    ):
        monkeypatch.setattr(services, name, _with("0"))
    monkeypatch.setattr(
        services,
        "with_fund_contributions",
        lambda _i, b, _base: FundContributions(b, Decimal(0), Decimal(0)),
    )
    monkeypatch.setattr(services, "with_sick_pay_supplement", lambda _i, b, _base: b)
    monkeypatch.setattr(
        services,
        "resolve_rates",
        lambda *_: SimpleNamespace(employee_rate=Decimal(0)),
    )
    inp = SimpleNamespace(
        rules=SimpleNamespace(inps=object()),
        monthly_gross=Decimal(1000),
        event_inps_base=Decimal(5),
        event_figurative_pay=Decimal(0),
        contract_type=_CONTRACT,
        category=_CATEGORY,
        occupational_fund=None,
    )
    breakdown, _ = services.run_contributions(cast("_AmountsInput", inp))
    assert seen == [(inp, _BREAKDOWN, Decimal(1006))]
    assert ended == [netted]
    assert breakdown is netted


def test_domestic_reads_the_contract(monkeypatch: pytest.MonkeyPatch) -> None:
    """The flat contributions take the contract of the run; no rate."""
    seen: list[object] = []

    def domestic(*args: object) -> ContributionBreakdown:
        seen.append(args[-1])
        return _BREAKDOWN

    monkeypatch.setattr(services, "compute_domestic_breakdown", domestic)
    inp = SimpleNamespace(
        rules=SimpleNamespace(inps=None),
        weekly_hours=None,
        additional_month=False,
        contributable_hours=None,
        domestic_hourly_rate=None,
        contract_type=_CONTRACT,
    )
    assert services.run_contributions(cast("_AmountsInput", inp)) == (
        _BREAKDOWN,
        Decimal(0),
    )
    assert seen == [_CONTRACT]
