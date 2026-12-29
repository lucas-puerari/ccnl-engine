"""Directly check a role-week list without a matching role."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.working_time.week.role.rules import with_role_week


def test_no_role_week_preserves_agreement() -> None:
    """The no-clause branch returns the exact same agreement."""
    ccnl = load_ccnl("chimica-affini-pmi-unionchimica")
    rules = ccnl.work_rules
    assert rules is not None
    supplements = rules.time_supplements
    assert supplements is not None
    without = ccnl.model_copy(
        update={
            "work_rules": rules.model_copy(
                update={
                    "time_supplements": supplements.model_copy(
                        update={"role_week": None, "role_weeks": ()}
                    )
                }
            )
        }
    )
    assert with_role_week(without, WeeklyHours(Decimal(48)), {"discontinuo"}) is without
    no_supplements = ccnl.model_copy(
        update={"work_rules": rules.model_copy(update={"time_supplements": None})}
    )
    assert (
        with_role_week(no_supplements, WeeklyHours(Decimal(48)), {"discontinuo"})
        is no_supplements
    )
