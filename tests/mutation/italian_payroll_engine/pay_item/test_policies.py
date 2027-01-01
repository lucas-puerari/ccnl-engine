"""Policy rules: how a rule is read and which one resolves a kind on a day.

A rule is in force from its first day through its last, both included; a rule
with no last day is open-ended.  The fields of the resolution are the rule's.
"""

from __future__ import annotations

from datetime import date
from typing import Literal

import pytest

from italian_payroll_engine.pay_item.policies import (
    PolicyContext,
    PolicyResolver,
    UnresolvablePolicyError,
    _Rule,
    require,
)


def _rule(**changes: object) -> _Rule:
    """Return a rule for base salaries from 1 January 2025, open-ended unless set.

    Returns:
        The parsed rule, with the fields given in ``changes`` replaced.
    """
    raw: dict[str, object] = {
        "policy_id": "p-base",
        "policy_version": "2025.1",
        "kinds": ["base_salary_earning"],
        "effective_from": "2025-01-01",
        "effective_until": None,
        "tax": "ordinary",
        "contribution": "included",
        "tfr": "included",
        "cost": "employer_cost",
        "legal_basis": "fixture",
    }
    raw.update(changes)
    return _Rule.from_dict(raw)


def test_a_rule_reads_its_version_and_both_its_dates() -> None:
    """Version 2025.1, in force from 1 January 2025 to 30 June 2026."""
    rule = _rule(effective_until="2026-06-30")

    assert rule.policy_version == "2025.1"
    assert rule.effective_from == date(2025, 1, 1)
    assert rule.effective_until == date(2026, 6, 30)


def test_a_rule_without_a_last_day_is_open_ended() -> None:
    """With no end date the rule has none, whatever the day."""
    assert _rule().effective_until is None


def test_a_rule_is_in_force_from_its_first_day() -> None:
    """On 1 January 2025 the rule applies; on 31 December 2024 it does not."""
    resolver = PolicyResolver([_rule()])

    first = resolver.resolve(
        "base_salary_earning", PolicyContext(2025, date(2025, 1, 1))
    )
    before = resolver.resolve(
        "base_salary_earning", PolicyContext(2024, date(2024, 12, 31))
    )

    assert first is not None
    assert before is None


def test_a_rule_ends_on_its_last_day_and_not_after() -> None:
    """Until 30 June 2026: the last day applies, 1 July 2026 has no rule."""
    resolver = PolicyResolver([_rule(effective_until="2026-06-30")])

    last = resolver.resolve(
        "base_salary_earning", PolicyContext(2026, date(2026, 6, 30))
    )
    after = resolver.resolve(
        "base_salary_earning", PolicyContext(2026, date(2026, 7, 1))
    )

    assert last is not None
    assert after is None


def test_the_resolution_carries_the_fields_of_its_rule() -> None:
    """A day in 2025 resolves to the rule's id, version, dates and legal basis."""
    resolver = PolicyResolver([_rule(effective_until="2026-06-30")])

    resolution = resolver.resolve(
        "base_salary_earning", PolicyContext(2025, date(2025, 6, 1))
    )

    assert resolution is not None
    assert resolution.policy_id == "p-base"
    assert resolution.policy_version == "2025.1"
    assert resolution.effective_from == date(2025, 1, 1)
    assert resolution.effective_until == date(2026, 6, 30)
    assert resolution.legal_basis == "fixture"


@pytest.mark.parametrize("axis", ["tax", "contribution", "tfr", "cost"])
def test_require_unknown_axis_reports_policy_and_resolution(
    axis: Literal["tax", "contribution", "tfr", "cost"],
) -> None:
    """An unknown axis blocks computation and identifies its source rule."""
    resolver = PolicyResolver([_rule(**{axis: "unknown"})])
    resolution = resolver.resolve(
        "base_salary_earning", PolicyContext(2025, date(2025, 6, 1))
    )
    assert resolution is not None

    with pytest.raises(UnresolvablePolicyError) as caught:
        require(resolution, axis)

    assert caught.value.policy_id == "p-base"
    assert caught.value.axis == axis
    assert caught.value.resolution is resolution


def test_unknown_axis_error_message_identifies_axis_and_policy() -> None:
    """The error message identifies the unresolved axis and its policy."""
    resolver = PolicyResolver([_rule(tax="unknown")])
    resolution = resolver.resolve(
        "base_salary_earning", PolicyContext(2025, date(2025, 6, 1))
    )
    assert resolution is not None

    with pytest.raises(UnresolvablePolicyError) as caught:
        require(resolution, "tax")

    assert str(caught.value) == "Policy axis 'tax' is UNKNOWN for policy 'p-base'"


def test_require_returns_resolution_when_selected_axis_is_concrete() -> None:
    """An unknown on another axis does not block a concrete tax treatment."""
    resolver = PolicyResolver([_rule(contribution="unknown")])
    resolution = resolver.resolve(
        "base_salary_earning", PolicyContext(2025, date(2025, 6, 1))
    )
    assert resolution is not None

    assert require(resolution, "tax") is resolution


def test_require_accepts_not_applicable() -> None:
    """Not applicable is a resolved outcome, unlike unknown."""
    resolver = PolicyResolver([_rule(tax="not_applicable")])
    resolution = resolver.resolve(
        "base_salary_earning", PolicyContext(2025, date(2025, 6, 1))
    )
    assert resolution is not None

    assert require(resolution, "tax") is resolution
