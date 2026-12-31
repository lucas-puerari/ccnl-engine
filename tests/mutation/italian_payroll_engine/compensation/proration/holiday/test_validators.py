"""Direct checks of separately paid holiday-count requirements."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.proration.holiday.validators import (
    paid_holiday_issue,
)
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.compensation.service_percentage.policies import (
    PercentageBasis,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.mutation.italian_payroll_engine.compensation.home_work import (
    test_policies as home,
)
from tests.mutation.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_HOURLY = HourlyBasis(Decimal(120), Decimal(173))
_PERCENTAGE = PercentageBasis(None, Decimal(173))


@pytest.fixture
def context() -> RunContext:
    """Use the hourly construction clause that pays specified holidays apart.

    Returns:
        The regular context with no holiday count.
    """
    return build_context(
        _req(4, slug="edilizia-ance", level="3"),
        bundled_repository(),
        bundled_policies(),
    )


@pytest.mark.parametrize(
    ("basis", "spec", "idle", "count", "expected"),
    [
        (_HOURLY, "with_holidays", False, None, True),
        (_HOURLY, "with_holidays", False, PaidHolidayDays(0), False),
        (_HOURLY, "with_holidays", True, None, False),
        (_HOURLY, "without_holidays", False, None, False),
        (_HOURLY, "missing", False, None, False),
        (_PERCENTAGE, "missing", False, None, True),
        (home._basis(None), "with_holidays", False, None, False),
        (None, "with_holidays", False, None, False),
    ],
)
def test_only_apart_holidays_require_a_count(
    context: RunContext,
    basis: HourlyBasis | None,
    spec: str,
    *,
    idle: bool,
    count: PaidHolidayDays | None,
    expected: bool,
) -> None:
    """Zero is known; earnings by piece, rather than hours, need no count."""
    ccnl = context.contract.ccnl
    hourly = ccnl.parameters.hourly_pay
    assert hourly is not None
    if spec == "without_holidays":
        hourly = hourly.model_copy(
            update={"holiday_hours": None, "holiday_provenance": None}
        )
    params = ccnl.parameters.model_copy(
        update={"hourly_pay": None if spec == "missing" else hourly}
    )
    ctx = replace(
        context,
        request=replace(context.request, paid_holiday_days=count),
        proration=replace(context.proration, hourly=basis, idle=idle),
        contract=replace(
            context.contract, ccnl=ccnl.model_copy(update={"parameters": params})
        ),
    )
    found = paid_holiday_issue(ctx)
    if expected:
        assert found is not None
        assert (found.code, found.fact, found.capability) == (
            "paid_holiday_days_unknown",
            "paid_holiday_days",
            "base_salary",
        )
        assert (found.status, found.cause, found.blocks) == (
            CalculationStatus.INCOMPLETE,
            IssueCause.FACT,
            True,
        )
    else:
        assert found is None
