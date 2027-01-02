"""Category resolution for the year payment calendar."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.year.payment.category.rules import (
    _category,
    _category_months,
    year_ccnl,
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
    ("category", "change"),
    [
        (
            WorkerCategory.OPERAIO,
            EmploymentChange(date(2026, 7, 1), category=WorkerCategory.IMPIEGATO),
        ),
        (None, EmploymentChange(date(2026, 7, 1), level_code="D1")),
    ],
    ids=["stated-category", "category-from-new-level"],
)
def test_change_to_differently_paid_category_rejects_the_year_calendar(
    category: WorkerCategory | None, change: EmploymentChange
) -> None:
    """D1 sets operaio's 12 payments instead of the default level 4's 14."""
    ccnl_id = "edilizia-pmi-confapi-aniem"
    worker = replace(commercio_l4(), ccnl_id=ccnl_id, category=category)
    with pytest.raises(
        InvalidInputError, match="between categories paid a different number of months"
    ) as exc:
        _category_months(load_ccnl(ccnl_id), year(worker, changes=(change,)))

    assert "one year calendar cannot price both" in str(exc.value)
    assert exc.value.feature == "tax_year"


def test_the_year_reads_the_payments_of_the_size_of_the_firm() -> None:
    """An oil firm of 10 employees pays 35% of a quattordicesima."""
    worker = replace(
        commercio_l4(), ccnl_id="alimentari-federalimentare", level_code="OL7"
    )
    oil = EmployerProfile(headcount=Headcount(10), subsector="olio_margarina")
    plan = replace(year(worker), employer=oil)
    ccnl = year_ccnl(load_ccnl(worker.ccnl_id), plan)

    months = ccnl.parameters.additional_months
    assert months.value_at(date(2026, 6, 1)) == Decimal("13.35")
