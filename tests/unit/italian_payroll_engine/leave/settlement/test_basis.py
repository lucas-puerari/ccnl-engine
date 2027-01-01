"""The day of ferie of a worker whose week is not that of the CCNL."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

_BASIS = LeaveTermination(
    ferie_divisor=Decimal(26),
    ferie_divisor_by_role={"night": Decimal(22), "guard": Decimal(24)},
    permits_hourly=True,
    provenance=RuleProvenance.model_validate({"status": "assumed"}),
)


@pytest.mark.parametrize(
    ("roles", "divisor"),
    [
        (None, 26),
        (frozenset(), 26),
        (frozenset({"foreman"}), 26),
        (frozenset({"guard"}), 24),
        (frozenset({"guard", "night", "foreman"}), 22),
    ],
)
def test_the_lowest_divisor_of_the_roles_held(
    roles: frozenset[str] | None, divisor: int
) -> None:
    """A role without a divisor of its own leaves that of the CCNL."""
    assert _BASIS.of_roles(roles).ferie_divisor == Decimal(divisor)


def test_the_rules_carry_the_basis_of_the_roles() -> None:
    """The rest of the rules stays, and they are the same when nothing changes."""
    rules = LeaveRules.model_validate({
        "default_annual_days": 20,
        "termination": _BASIS.model_dump(),
    })
    bare = LeaveRules.model_validate({"default_annual_days": 20})

    held = rules.for_roles(frozenset({"guard"}))

    assert held.termination == _BASIS.of_roles(frozenset({"guard"}))
    assert held.default_annual_days == rules.default_annual_days
    assert rules.for_roles(None) is rules
    assert bare.for_roles(frozenset({"guard"})) is bare
