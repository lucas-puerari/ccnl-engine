"""Holiday category notices for days not covered by the general rule."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.holiday.category.rules import (
    category_holidays,
    holiday_category_issue,
)
from italian_payroll_engine.types import present

_FIRST, _LAST = date(2026, 12, 25), date(2026, 12, 26)


@pytest.mark.parametrize("general_exists", [True, False])
def test_category_only_holidays_subtract_general_coverage(general_exists: bool) -> None:
    """Only the special clause covers the day after Christmas."""
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    work = present(ccnl.work_rules)
    general = present(work.sickness_rules)
    specific = general.model_copy()
    covered = Mock(side_effect=[frozenset({_FIRST, _LAST}), frozenset({_FIRST})])
    ccnl = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "sickness_rules": general if general_exists else None,
                    "sickness_rules_by_category": {WorkerCategory.OPERAIO: specific},
                }
            )
        }
    )
    assert category_holidays(ccnl, None, covered) == (
        {_LAST} if general_exists else {_FIRST, _LAST}
    )
    assert category_holidays(ccnl, WorkerCategory.OPERAIO, covered) == frozenset()


@pytest.mark.parametrize(
    ("day", "rate", "asked"),
    [
        (_FIRST, Decimal(".8"), True),
        (_LAST, Decimal(1), False),
        (date(2026, 12, 24), Decimal(".8"), False),
    ],
)
def test_only_a_holiday_in_a_reduced_paid_segment_needs_a_category(
    day: date, rate: Decimal, asked: bool
) -> None:
    """The first day is included, but a full-rate or outside day is not queried."""
    segment = SickDaySegment(
        _FIRST, _LAST, 4, SickDayKind.INDEMNIFIED, Decimal(".5"), rate
    )
    issue = holiday_category_issue("sickness", [day], [segment])
    if asked:
        assert issue is not None
        assert (issue.code, issue.fact, issue.status) == (
            "absence_holiday_category_unknown",
            "category",
            CalculationStatus.INCOMPLETE,
        )
    else:
        assert issue is None
