"""Category resolution for the year payment calendar."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.year.payment.category.rules import (
    _category,
    _category_months,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)


def test_unstated_category_is_resolved_from_matching_level() -> None:
    """The level's category applies when employment does not state one."""
    worker = replace(commercio_l4(), category=None)
    ccnl = load_ccnl(worker.ccnl_id)
    level = next(lv for lv in ccnl.levels if lv.code == worker.level_code)
    level = level.model_copy(update={"category": WorkerCategory.IMPIEGATO})
    ccnl = ccnl.model_copy(update={"levels": (level,)})
    assert _category(ccnl, worker) == WorkerCategory.IMPIEGATO


def test_unrelated_change_keeps_worker_category_months() -> None:
    """A change of hours does not switch the worker to default month counts."""
    ccnl_id = "edilizia-pmi-confapi-aniem"
    worker = replace(commercio_l4(), ccnl_id=ccnl_id, category=WorkerCategory.OPERAIO)
    change = EmploymentChange(date(2026, 7, 1), weekly_hours=WeeklyHours(Decimal(20)))
    ccnl = load_ccnl(ccnl_id)
    resolved = _category_months(ccnl, year(worker, changes=(change,)))
    assert (
        resolved.parameters.additional_months
        == (ccnl.parameters.additional_months_by_category[WorkerCategory.OPERAIO])
    )


@pytest.mark.parametrize(
    "explanation",
    [
        "between categories paid a different number of months",
        "one year calendar cannot price both",
    ],
)
def test_change_to_differently_paid_category_explains_rejection(
    explanation: str,
) -> None:
    """The error explains why one calendar cannot price both categories."""
    ccnl_id = "edilizia-pmi-confapi-aniem"
    worker = replace(commercio_l4(), ccnl_id=ccnl_id, category=WorkerCategory.OPERAIO)
    change = EmploymentChange(date(2026, 7, 1), category=WorkerCategory.IMPIEGATO)
    with pytest.raises(InvalidInputError, match=explanation):
        _category_months(load_ccnl(ccnl_id), year(worker, changes=(change,)))
