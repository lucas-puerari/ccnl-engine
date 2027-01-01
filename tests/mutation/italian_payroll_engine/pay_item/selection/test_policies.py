"""Selection policies resolve matching kinds within inclusive effective dates."""

from datetime import date

from italian_payroll_engine.pay_item.selection.policies import (
    ContributionTreatment,
    CostTreatment,
    PayItemPolicy,
    PolicyDecision,
    TaxTreatment,
    TfrTreatment,
)


def _policy(until: date | None) -> PayItemPolicy:
    """Build a base salary policy starting on 1 January 2025.

    Returns:
        The policy with the specified last day, if any.
    """
    decision = PolicyDecision(
        policy_id="base",
        policy_version="1",
        effective_from=date(2025, 1, 1),
        effective_until=until,
        tax_treatment=TaxTreatment.ORDINARY,
        contribution_treatment=ContributionTreatment.INCLUDED,
        tfr_treatment=TfrTreatment.INCLUDED,
        cost_treatment=CostTreatment.EMPLOYER_COST,
        legal_basis="fixture",
    )
    return PayItemPolicy(
        policy_id="base",
        policy_version="1",
        applies_to_kinds=("base_salary",),
        effective_from=date(2025, 1, 1),
        effective_until=until,
        default_decision=decision,
    )


def test_matching_kind_resolves_on_first_day() -> None:
    """The first effective day is included for a matching kind."""
    policy = _policy(date(2025, 6, 30))
    assert policy.resolve("base_salary", date(2025, 1, 1)) == policy.default_decision


def test_other_kind_does_not_resolve() -> None:
    """A different kind is outside the policy's scope."""
    policy = _policy(date(2025, 6, 30))
    assert policy.resolve("bonus", date(2025, 3, 1)) is None


def test_before_first_day_does_not_resolve() -> None:
    """A matching kind is not covered before the effective period."""
    policy = _policy(date(2025, 6, 30))
    assert policy.resolve("base_salary", date(2024, 12, 31)) is None


def test_matching_kind_resolves_on_last_day() -> None:
    """The last effective day is included."""
    policy = _policy(date(2025, 6, 30))
    assert policy.resolve("base_salary", date(2025, 6, 30)) == policy.default_decision


def test_after_last_day_does_not_resolve() -> None:
    """A matching kind is not covered after the effective period."""
    policy = _policy(date(2025, 6, 30))
    assert policy.resolve("base_salary", date(2025, 7, 1)) is None


def test_open_ended_policy_resolves_later_day() -> None:
    """A missing end date leaves the policy in force."""
    policy = _policy(None)
    assert policy.resolve("base_salary", date(2026, 1, 1)) == policy.default_decision
