"""An element the clause names as excluded never joins the base of a percentage."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.base.rules import eligible

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Allowance


@pytest.mark.parametrize(
    ("code", "kind", "joins"),
    [
        ("evr", "territorial", False),
        ("evr", "individual", False),
        ("evr", "company", False),
        ("its", "territorial", True),
        ("superminimo", "individual", True),
        ("premio", "company", False),
        ("CONTINGENZA", "", True),
        ("EDR", "", False),
    ],
)
def test_the_riposi_of_the_building_crafts(code: str, kind: str, joins: bool) -> None:
    """Named, individual and territorial elements join, the EVR never does."""
    spec = load_ccnl("edilizia-artigianato-cna").parameters.hourly_pay
    assert spec is not None
    element = SimpleNamespace(
        code=code,
        hourly_percentage_bases=(),
        individual=kind == "individual",
        territorial=kind == "territorial",
        company=kind == "company",
    )
    assert eligible(spec.percentages[0], cast("Allowance", element)) is joins
