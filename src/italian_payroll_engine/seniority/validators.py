"""Invariants of the seniority increment rules, checked when they load."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.seniority.models import SeniorityIncrements

__all__ = [
    "check_cadence_change",
    "check_flat_constraints",
    "check_former_training",
    "check_tiered_constraints",
]


def check_cadence_change(self: SeniorityIncrements) -> None:
    """Keep a cadence change to the plain service of a flat ladder.

    Raises:
        ValueError: If a field that moves the first increment or the
            months counted is set alongside ``cadence_change``.
    """
    moved = {
        "tiers": bool(self.tiers),
        "first_cadence_months": self.first_cadence_months is not None,
        "first_cadence_months_by_level": bool(self.first_cadence_months_by_level),
        "first_cadence_months_by_category": bool(self.first_cadence_months_by_category),
        "counted_from_age": self.counted_from_age is not None,
        "freezes": bool(self.freezes),
        "apprenticeship_credit_share": self.apprenticeship_credit_share is not None,
    }
    set_fields = [name for name, on in moved.items() if on]
    if set_fields:
        joined = ", ".join(set_fields)
        msg = f"seniority_increments.cadence_change is not supported with {joined}"
        raise ValueError(msg)


def check_former_training(self: SeniorityIncrements) -> None:
    """Tie the training left out to the day the apprentices count from.

    Raises:
        ValueError: If ``former_training_excluded`` has no such day.
    """
    if self.former_training_excluded and self.apprentice_counted_from is None:
        msg = (
            "seniority_increments.former_training_excluded needs "
            "apprentice_counted_from"
        )
        raise ValueError(msg)


def check_tiered_constraints(self: SeniorityIncrements) -> None:
    """Validate invariants that apply only when ``tiers`` is non-empty.

    Raises:
        ValueError: If flat-mode fields are set alongside tiers, or if
            ``maximum_count`` does not equal the sum of tier capacities.
    """
    if self.amount_by_level:
        msg = (
            "seniority_increments.tiers and amount_by_level are mutually "
            "exclusive: use tiers for multi-tier ladders, amount_by_level "
            "for uniform-cadence contracts"
        )
        raise ValueError(msg)
    flat_only: dict[str, object] = {
        "first_cadence_months": self.first_cadence_months,
        "first_cadence_months_by_level": self.first_cadence_months_by_level,
        "first_cadence_months_by_category": self.first_cadence_months_by_category,
        "maximum_count_by_level": self.maximum_count_by_level,
        "maximum_count_by_category": self.maximum_count_by_category,
        "amount_by_level_by_category": self.amount_by_level_by_category,
        "amount_by_level_by_role": self.amount_by_level_by_role,
    }
    set_fields = [k for k, v in flat_only.items() if v]
    if set_fields:
        joined = ", ".join(set_fields)
        msg = (
            "seniority_increments.tiers is set; the following flat-mode "
            f"fields are not allowed in tiered mode: {joined}"
        )
        raise ValueError(msg)
    tier_sum = sum(t.maximum_count for t in self.tiers)
    if self.maximum_count != tier_sum:
        msg = (
            f"seniority_increments.maximum_count ({self.maximum_count}) "
            f"must equal the sum of tier maximum_count values ({tier_sum})"
        )
        raise ValueError(msg)


def check_flat_constraints(self: SeniorityIncrements) -> None:
    """Validate invariants that apply when ``tiers`` is empty (flat mode).

    Raises:
        ValueError: If ``maximum_count > 0`` but no amounts are defined,
            or if a first-cadence override is below ``cadence_months``,
            or if a per-level/per-category maximum count is negative.
    """
    if (
        self.maximum_count > 0
        and not self.amount_by_level
        and not self.amount_by_level_by_category
        and not self.amount_by_level_by_role
    ):
        msg = (
            "seniority_increments.maximum_count > 0 but neither "
            "amount_by_level nor amount_by_level_by_category is populated; "
            "add amounts or set maximum_count to 0 to disable scatti"
        )
        raise ValueError(msg)
    candidates = [("first_cadence_months", self.first_cadence_months)]
    candidates += [
        (f"first_cadence_months_by_level[{code!r}]", months)
        for code, months in self.first_cadence_months_by_level.items()
    ]
    candidates += [
        (f"first_cadence_months_by_category[{cat.value!r}]", months)
        for cat, months in self.first_cadence_months_by_category.items()
    ]
    for name, months in candidates:
        if months is not None and months < self.cadence_months:
            msg = f"{name} ({months}) must be >= cadence_months ({self.cadence_months})"
            raise ValueError(msg)
    for code, count in self.maximum_count_by_level.items():
        if count < 0:
            msg = f"maximum_count_by_level[{code!r}] must be >= 0, got {count}"
            raise ValueError(msg)
    for cat, count in self.maximum_count_by_category.items():
        if count < 0:
            msg = f"maximum_count_by_category[{cat.value!r}] must be >= 0, got {count}"
            raise ValueError(msg)
