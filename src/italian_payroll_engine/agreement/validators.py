"""Validation helpers for CCNL cross-field checks."""

from datetime import date
from decimal import Decimal
from typing import Any

from italian_payroll_engine.agreement.validity.rules import SeriesGapError
from italian_payroll_engine.seniority.models import SeniorityIncrements


def _check_salary_ordering_at_date(sorted_levels: list[Any], check_date: date) -> None:
    """Verify that base salaries are non-decreasing across levels on one date.

    Raises:
        ValueError: If any level earns less than a lower-ordered level on that date.
    """
    prev_value: Decimal | None = None
    prev_code: str = ""
    for lv in sorted_levels:
        try:
            value = lv.base_salary.value_at(check_date)
        except SeriesGapError:
            continue
        if prev_value is not None and value < prev_value:
            msg = (
                f"salary ordering violated on {check_date}: "
                f"level {lv.code!r} (order={lv.order}) "
                f"earns {value} < level {prev_code!r} earns {prev_value}"
            )
            raise ValueError(msg)
        prev_value = value
        prev_code = lv.code


def _assert_level_provenance(level: Any) -> None:  # noqa: ANN401
    """Check that all non-gap salary periods and allowances carry provenance.

    Gap periods are exempt: they hold no source data.

    Raises:
        ValueError: If provenance is missing on the level itself, any non-gap
            salary period, or any fixed allowance.
    """
    prefix = f"level {level.code!r}"
    if level.provenance is None:
        msg = f"{prefix}: provenance is required"
        raise ValueError(msg)
    for i, period in enumerate(level.base_salary.periods):
        if period.is_gap:
            continue
        if period.provenance is None:
            msg = f"{prefix}: base_salary.periods[{i}].provenance is required"
            raise ValueError(msg)
    for allowance in level.fixed_allowances:
        if allowance.provenance is None:
            msg = f"{prefix}: allowance {allowance.code!r}.provenance is required"
            raise ValueError(msg)


def _check_flat_level_codes(existing: set[str], si: SeniorityIncrements) -> None:
    cohort = si.in_service_cohort
    for field_name, mapping in (
        ("amount_by_level", si.amount_by_level),
        ("maximum_count_by_level", si.maximum_count_by_level),
        ("first_cadence_months_by_level", si.first_cadence_months_by_level),
        (
            "in_service_cohort.maximum_count_by_level",
            {} if cohort is None else cohort.maximum_count_by_level,
        ),
    ):
        for code in mapping:
            if code not in existing:
                msg = (
                    f"seniority_increments.{field_name} references level "
                    f"code {code!r} which does not exist in levels"
                )
                raise ValueError(msg)


def _check_category_level_codes(existing: set[str], si: SeniorityIncrements) -> None:
    for role, amounts in si.amount_by_level_by_role.items():
        for code in amounts:
            if code not in existing:
                msg = (
                    f"seniority_increments.amount_by_level_by_role[{role!r}] "
                    f"references level code {code!r} which does not exist in levels"
                )
                raise ValueError(msg)
    for cat, cat_amounts in si.amount_by_level_by_category.items():
        for code in cat_amounts:
            if code not in existing:
                msg = (
                    f"seniority_increments.amount_by_level_by_category"
                    f"[{cat!r}] references level code {code!r} which "
                    f"does not exist in levels"
                )
                raise ValueError(msg)


def _check_tier_level_codes(existing: set[str], si: SeniorityIncrements) -> None:
    for i, tier in enumerate(si.tiers):
        for code in tier.amount_by_level:
            if code not in existing:
                msg = (
                    f"seniority_increments.tiers[{i}].amount_by_level "
                    f"references level code {code!r} which does not exist "
                    f"in levels"
                )
                raise ValueError(msg)


def _assert_unique(field: str, values: list[object]) -> None:
    if len(values) != len(set(values)):
        msg = f"level {field} values must be unique, got: {values}"
        raise ValueError(msg)


def _collect_transition_dates(levels: list[Any]) -> set[date]:
    all_dates: set[date] = set()
    for lv in levels:
        all_dates.update(period.valid_from for period in lv.base_salary.periods)
    return all_dates


def _check_passages(levels: list[Any]) -> None:
    order = {level.code: level.order for level in levels}
    for level in levels:
        for passage in level.passages:
            if order.get(passage.to, level.order) <= level.order:
                msg = f"level {level.code} has a passage to no higher level"
                raise ValueError(msg)
