"""Inputs the INPS decisions record about the minimum base."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.contribution.decision.services import _minimum_inputs, _pair
from italian_payroll_engine.contribution.minimum_base.results import (
    MinimumBase,
    MinimumBaseReason,
)
from tests.unit.italian_payroll_engine.builders import make_year_rules

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal


def test_unversioned_rules_still_record_both_contributions() -> None:
    """Without optional metadata the rule year remains visible on both sides."""
    rules = make_year_rules().model_copy(update={"inps_ruleset": None})
    ctx = cast(
        "RunContext", SimpleNamespace(contract=SimpleNamespace(year_rules=rules))
    )
    employee, employer = _pair(
        ctx,
        "rates_applied",
        ("test:inps", None),
        ({"rate": _D("0.10")}, {"rate": _D("0.20")}),
        (_D(10), _D(20)),
    )
    assert [(d.capability, d.amount) for d in (employee, employer)] == [
        ("inps_employee", _D(10)),
        ("inps_employer", _D(20)),
    ]
    assert all(
        d.source is None and d.rule_version == str(rules.year)
        for d in (employee, employer)
    )


def test_rules_without_a_minimum_say_so() -> None:
    """A repository whose INPS rules carry no minimum base."""
    assert _minimum_inputs(_D("1437.20"), None) == {"minimum_base": "not_modelled"}


def test_undetermined_minimum_records_none_and_its_bound() -> None:
    """An open minimum records the base, no minimum, the bound and why."""
    minimum = MinimumBase(_D("900"), _D("1511.38"), MinimumBaseReason.PARTIAL_MONTH)

    assert _minimum_inputs(_D("900"), minimum) == {
        "actual_base": _D("900"),
        "minimum_base": "none",
        "minimum_base_bound": _D("1511.38"),
        "minimum_base_reason": "partial_month",
    }
