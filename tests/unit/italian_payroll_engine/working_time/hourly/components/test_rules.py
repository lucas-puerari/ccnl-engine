"""Which CCNLs give the engine an hourly base for every level."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.working_time.hourly.components.rules import (
    components,
    derives_hourly_base,
)
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Allowance


def test_a_ccnl_with_a_verified_record_and_a_divisor_has_the_base() -> None:
    """Commercio: verified record of the hourly base, divisor 168."""
    assert derives_hourly_base(load_ccnl("commercio-confcommercio")) is True


def test_a_ccnl_without_a_verified_record_has_no_base() -> None:
    """AFAM records no verified hourly base."""
    assert derives_hourly_base(load_ccnl("afam-aran")) is False


def test_a_verified_record_without_any_divisor_gives_no_base() -> None:
    """Commercio with its divisor removed: no level has one of its own."""
    ccnl = load_ccnl("commercio-confcommercio")
    empty = ccnl.parameters.hourly_divisor.model_copy(update={"periods": ()})
    parameters = ccnl.parameters.model_copy(update={"hourly_divisor": empty})

    assert derives_hourly_base(ccnl.model_copy(update={"parameters": parameters})) is (
        False
    )


def _allowance(code: str, level: str | None) -> Allowance:
    return cast(
        "Allowance",
        SimpleNamespace(
            code=code,
            territorial=level == "territorial",
            company=level == "company",
        ),
    )


def test_the_minimum_with_the_second_level_takes_no_other_allowance() -> None:
    """The base, then the territorial and company elements: no scatti."""
    chain = MonthlyPayChain(
        base=Decimal(2000),
        seniority=Decimal(100),
        allowances=(
            (_allowance("national", None), Decimal(10)),
            (_allowance("province", "territorial"), Decimal(20)),
            (_allowance("firm", "company"), Decimal(30)),
        ),
    )

    found = components(chain, HourlyBaseMethod.MINIMO_E_SECONDO_LIVELLO, ())

    assert found == (
        ("base_salary", Decimal(2000)),
        ("province", Decimal(20)),
        ("firm", Decimal(30)),
    )
