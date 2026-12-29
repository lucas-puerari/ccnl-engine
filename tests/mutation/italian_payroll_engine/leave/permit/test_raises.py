"""The yearly pool a role raises, Turismo art. 114 c. 5: 116 hours."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.permit.models import (
    PermitRaise,
    PermitRules,
    WeekAbsorption,
)
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from collections.abc import Iterable

_ROLE = "flessibilita_estesa"


def _pool() -> PermitRules:
    rules = load_ccnl("turismo-federalberghi").work_rules
    assert rules is not None
    assert rules.leave_rules is not None
    (pool,) = rules.leave_rules.permits
    assert pool.bucket is LeaveBucket.ROL
    return pool


def _raised(hours: Iterable[int]) -> PermitRules:
    (rule,) = _pool().raises
    return _pool().model_copy(
        update={
            "raises": tuple(
                rule.model_copy(update={"hours": Decimal(h)}) for h in hours
            )
        }
    )


@pytest.mark.parametrize(
    ("subsector", "roles", "hours"),
    [
        (None, frozenset({_ROLE}), 116),
        ("stabilimenti_balneari", frozenset({_ROLE}), 116),
        (None, frozenset({"qualifica_notturna"}), 104),
        ("stabilimenti_balneari", frozenset(), 108),
        (None, None, 104),
    ],
)
def test_the_figure_replaces_the_base(
    subsector: str | None, roles: frozenset[str] | None, hours: int
) -> None:
    """116 whatever the base was, for the holders of the role alone."""
    assert _pool().hours_for(20, subsector=subsector, roles=roles) == Decimal(hours)


@pytest.mark.parametrize(("raises", "hours"), [((90,), 104), ((128, 116), 128)])
def test_it_never_lowers_the_pool(raises: tuple[int, ...], hours: int) -> None:
    """The highest of the base and of the figures held."""
    held = frozenset({_ROLE})
    assert _raised(raises).hours_for(20, roles=held) == Decimal(hours)


def test_exact_role_figure_can_lower_the_base_and_combines_qualifying_roles() -> None:
    """The squad's 52 hours are not the daytime worker's 56 hours."""
    rules = load_ccnl("tessile-smi").work_rules
    assert rules is not None
    assert rules.leave_rules is not None
    rol = next(p for p in rules.leave_rules.permits if p.bucket is LeaveBucket.ROL)
    assert rol.hours_for(20, roles=frozenset()) == Decimal(56)
    assert rol.hours_for(20, roles=frozenset({"squadre"})) == Decimal(52)
    assert rol.hours_for(20, roles=frozenset({"squadre_50_notti"})) == Decimal(60)
    assert rol.hours_for(
        20, roles=frozenset({"squadre", "squadre_50_notti"})
    ) == Decimal(60)
    assert rol.hours_for(20, roles=frozenset({_ROLE})) == Decimal(56)


def test_a_shorter_week_absorbs_the_raised_pool() -> None:
    """The absorption comes after: 116 - 16 = 100."""
    absorbed = WeekAbsorption(weekly_hours=Decimal(38), hours=Decimal(16))
    pool = _pool().model_copy(update={"week_absorption": (absorbed,)})
    held = frozenset({_ROLE})
    assert pool.hours_for(20, Decimal(38), roles=held) == Decimal(100)


def test_the_figure_is_positive() -> None:
    """A pool cannot be raised to nothing."""
    (rule,) = _pool().raises
    with pytest.raises(ValidationError, match="hours"):
        PermitRaise.model_validate(rule.model_dump() | {"hours": 0})
