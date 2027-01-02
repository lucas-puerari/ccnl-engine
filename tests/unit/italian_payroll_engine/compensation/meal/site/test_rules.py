"""Tax-exempt site meal caps and the missing-day notice."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.meal.site.rules import (
    _paid,
    site_meal_exempt,
    site_meal_issue,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.category.models import WorkerCategory
from tests.unit.italian_payroll_engine.working_time.category.builders import context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("site", "category", "exempt"),
    [
        (2, WorkerCategory.IMPIEGATO, "10.58"),
        (0, WorkerCategory.OPERAIO, "0"),
        (None, WorkerCategory.OPERAIO, "12"),
        (None, WorkerCategory.IMPIEGATO, "0"),
    ],
)
def test_site_day_count_caps_only_the_eligible_allowance(
    site: int | None, category: WorkerCategory, exempt: str
) -> None:
    """Two days exempt 10.58; three are capped at the 12 actually paid."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(site_presence_days=site, presence_days=3),
            worker_category=category,
            var_pay_rules=SimpleNamespace(
                site_meal=SimpleNamespace(daily_cap=Decimal("5.29"))
            ),
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(
                    parameters=SimpleNamespace(site_meal_codes=("mensa",))
                )
            ),
            chain=SimpleNamespace(
                allowances=(
                    (SimpleNamespace(code="mensa"), Decimal(12)),
                    (SimpleNamespace(code="other"), Decimal(25)),
                )
            ),
        ),
    )
    assert site_meal_exempt(ctx) == Decimal(exempt)
    issue = site_meal_issue(ctx)
    if site is None and category is WorkerCategory.IMPIEGATO:
        assert issue is not None
        assert (issue.code, issue.capability, issue.fact) == (
            "site_meal_days_unknown",
            "territorial_supplement",
            "site_presence_days",
        )
        assert (issue.status, issue.cause, issue.blocks) == (
            CalculationStatus.PROVISIONAL,
            IssueCause.FACT,
            False,
        )
        assert issue.message == (
            "the indennità sostitutiva di mensa of a site worker is exempt up "
            "to the daily cap of TUIR art. 51 c. 2 lett. c) on the days at "
            "the site, which are not stated: it is taxed in full; state "
            "PeriodFacts.site_presence_days"
        )
    else:
        assert issue is None


def test_no_site_meal_allowance_sums_to_decimal_zero() -> None:
    """The paid subtotal stays in Decimal even when no allowance qualifies."""
    ctx = context("vigilanza-privata-assiv", "4", category=WorkerCategory.OPERAIO)

    paid = _paid(ctx)

    assert isinstance(paid, Decimal)
    assert paid == Decimal(0)
