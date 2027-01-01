"""Validation of policy kind coverage and inclusive effective periods."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.pay_item import loaders
from italian_payroll_engine.pay_item.loaders import (
    _LEDGER_ONLY_KINDS,
    _pay_item_kinds,
    _validate_coverage,
)
from italian_payroll_engine.pay_item.loaders import (
    _rule as parse_rule,
)
from tests.mutation.italian_payroll_engine.pay_item.test_policies import _rule

if TYPE_CHECKING:
    from italian_payroll_engine.pay_item.policies import _Rule


def _complete_rule(**changes: object) -> _Rule:
    """Return a rule covering every required kind.

    Returns:
        The rule with any supplied field changes.
    """
    return _rule(kinds=sorted(_pay_item_kinds() | _LEDGER_ONLY_KINDS), **changes)


def test_missing_and_unknown_kinds_raise_integrity_error() -> None:
    """A document with both a missing kind and an unknown kind is invalid."""
    missing = sorted(_pay_item_kinds() | _LEDGER_ONLY_KINDS)
    expected = (
        "pay-item policy kind coverage mismatch: "
        f"missing={missing}, unknown=['not_a_pay_item']"
    )
    with pytest.raises(DataIntegrityError) as exc:
        _validate_coverage([_rule(kinds=["not_a_pay_item"])])
    assert str(exc.value) == expected


def test_open_ended_period_overlaps_a_later_period() -> None:
    """A rule without an end overlaps every later rule for the same kind."""
    rules = [_complete_rule(), _rule(effective_from="2026-01-01")]
    with pytest.raises(DataIntegrityError) as exc:
        _validate_coverage(rules)
    assert str(exc.value) == (
        "pay-item policy periods overlap for kind 'base_salary_earning'"
    )


def test_separate_periods_do_not_overlap() -> None:
    """A rule starting the day after the previous end is valid."""
    rules = [
        _complete_rule(effective_until="2025-12-31"),
        _rule(effective_from="2026-01-01"),
    ]
    _validate_coverage(rules)


def test_periods_sharing_an_endpoint_overlap() -> None:
    """Both periods include 31 December, so they overlap on that day."""
    rules = [
        _complete_rule(effective_until="2025-12-31"),
        _rule(effective_from="2025-12-31"),
    ]
    with pytest.raises(DataIntegrityError):
        _validate_coverage(rules)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, "pay-item policy entry 7 is not an object"),
        ({}, "invalid pay-item policy entry 7: 'effective_until'"),
        (
            {"policy_id": ""},
            "pay-item policy entry 7 has empty identity or legal basis",
        ),
        ({"kinds": []}, "pay-item policy entry 7 has no non-empty kind"),
        (
            {"kinds": ["base_salary_earning", "base_salary_earning"]},
            "pay-item policy entry 7 repeats a kind",
        ),
        (
            {"effective_until": "2024-12-31"},
            "pay-item policy entry 7 ends before it starts",
        ),
    ],
)
def test_invalid_rule_diagnostic(raw: object, expected: str) -> None:
    """Malformed entries report their index and the violated rule."""
    if isinstance(raw, dict) and raw:
        entry: object = {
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
            **raw,
        }
    else:
        entry = raw
    with pytest.raises(DataIntegrityError) as exc:
        parse_rule(7, entry)
    assert str(exc.value) == expected


def test_non_list_document_diagnostic() -> None:
    """A policy document must be a list of rules."""
    with pytest.raises(DataIntegrityError) as exc:
        loaders._parse_policy_rules({})
    assert str(exc.value) == "pay-item policy document must be a list"


def test_invalid_json_diagnostic(monkeypatch: pytest.MonkeyPatch) -> None:
    """Invalid bundled JSON produces a data integrity error identifying the file."""
    monkeypatch.setattr(loaders, "read_resource", lambda _path: "{")
    with pytest.raises(DataIntegrityError) as exc:
        loaders.load_policy_resolver()
    assert str(exc.value) == "pay_item/italy.json is not valid JSON"
