"""Which CCNLs give the engine an hourly base for every level."""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.working_time.hourly.components.rules import (
    derives_hourly_base,
)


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
