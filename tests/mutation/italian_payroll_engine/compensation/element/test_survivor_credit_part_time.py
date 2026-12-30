"""Recognised increment credit and the public part-time limitation path."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _resolve_chain
from italian_payroll_engine.employment.inputs import Permanent
from tests.unit.italian_payroll_engine.compensation.element.builders import (
    CHAIN_SENIORITY,
    CHAIN_WORKER,
)


@pytest.mark.parametrize(
    ("hours", "base", "step", "path"),
    [
        (None, "2109.29", "9.94", ()),
        (
            Decimal(20),
            "1054.65",
            "4.97",
            ("calzaturiero-assocalzaturifici/part_time_scaling",),
        ),
    ],
)
def test_credited_increment_months_are_distinct_from_service(
    hours: Decimal | None, base: str, step: str, path: tuple[str, ...]
) -> None:
    """Footwear 6: 24 credited months buy 9.94 despite zero current service.

    At 20/40 hours base 2109.29 / 2 = 1054.65 and step 9.94 / 2 = 4.97.
    """
    ccnl = load_ccnl("calzaturiero-assocalzaturifici")
    chain, scaling = _resolve_chain(
        ccnl,
        ccnl.level_by_code("6"),
        Permanent(),
        date(2026, 6, 1),
        worker=replace(
            CHAIN_WORKER,
            weekly_hours=hours,
            full_time_weekly_hours=Decimal(40) if hours is not None else None,
        ),
        service=replace(CHAIN_SENIORITY, months=0, increment_months=24),
    )
    assert scaling is None
    assert (chain.base, chain.seniority, chain.allowances, chain.limitations) == (
        Decimal(base),
        Decimal(step),
        (),
        path,
    )
