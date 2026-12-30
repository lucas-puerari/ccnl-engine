"""Which stated elements join the percentages of the operai of Edilizia ANCE."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.base.rules import eligible

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Allowance


@pytest.mark.parametrize("percentage", [0, 1, 2], ids=["riposi", "cassa", "railway"])
@pytest.mark.parametrize(
    ("code", "kind", "joins"),
    [
        ("evr", "territorial", False),
        ("evr", "individual", False),
        ("its", "territorial", True),
        ("superminimo", "individual", True),
        ("premio", "company", False),
        ("CONTINGENZA", "", True),
        ("EDR", "", False),
    ],
)
def test_the_elements_of_a_percentage(
    percentage: int, code: str, kind: str, *, joins: bool
) -> None:
    """Named, individual and territorial elements join, the EVR never does."""
    spec = load_ccnl("edilizia-ance").parameters.hourly_pay
    assert spec is not None
    element = SimpleNamespace(
        code=code,
        hourly_percentage_bases=(),
        individual=kind == "individual",
        territorial=kind == "territorial",
        company=kind == "company",
    )
    allowance = cast("Allowance", element)
    assert eligible(spec.percentages[percentage], allowance) is joins
