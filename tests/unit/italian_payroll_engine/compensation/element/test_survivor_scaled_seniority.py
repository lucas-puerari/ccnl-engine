"""An apprentice's increments follow the agreement's scaling clause."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _contract_chain
from italian_payroll_engine.employment.inputs import Apprentice


def test_footwear_apprentice_scales_both_base_and_increment() -> None:
    """Footwear level 6: base 2109.29 x 80% = 1687.43; step 9.94 x 80% = 7.95."""
    ccnl = load_ccnl("calzaturiero-assocalzaturifici")
    chain, scaling = _contract_chain(
        ccnl,
        ccnl.level_by_code("6"),
        Apprentice(5, track="prof_L6_L8"),
        date(2026, 6, 1),
        seniority_months=24,
        increment_months=24,
        roles=frozenset(),
        worker_category=None,
        hired_on=None,
    )
    assert (chain.base, chain.seniority, chain.allowances, chain.limitations) == (
        Decimal("1687.43"),
        Decimal("7.95"),
        (),
        (),
    )
    assert scaling is not None
    assert scaling.percentage == Decimal("0.80")
    assert scaling.scaled == ("base_salary", "seniority")
    assert scaling.unscaled == ()
