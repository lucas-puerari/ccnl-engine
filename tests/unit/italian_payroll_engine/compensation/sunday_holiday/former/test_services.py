"""The former holiday of a worker paid by the hour (Edilizia ANCE art. 17).

Level 3 of the operai in 2026: 11.40 an hour, 91.20 for the 4 November, a
Wednesday.  A clause is swapped to see what each part of it decides.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.compensation.sunday_holiday.former import services
from italian_payroll_engine.compensation.sunday_holiday.posting.services import (
    SundayHoliday,
)
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import MilitaryRecallEvent, WorkInjuryEvent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.unit.italian_payroll_engine.absence.insured.builders import insured_request

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext


def _november_context(
    *events: WorkEvent, employment: EmploymentPeriod | None = None
) -> RunContext:
    request = replace(
        insured_request(11, *events, slug="edilizia-ance", level="3"),
        ordinary_hours_worked=ContributableHours(Decimal(80)),
        employment_period=employment,
    )
    return build_context(request, bundled_repository(), bundled_policies())


def _with_codes(ctx: RunContext, *codes: str) -> RunContext:
    ccnl = ctx.contract.ccnl
    work = ccnl.work_rules
    assert work is not None
    assert work.sunday_holidays is not None
    clause = work.sunday_holidays.model_copy(update={"former_days_by_hour": codes})
    work = work.model_copy(update={"sunday_holidays": clause})
    return replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"work_rules": work})
        ),
    )


def _series(value: str) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(value)
            ),
        )
    )


@pytest.mark.parametrize(
    ("missing", "additional_day"),
    [
        (None, False),
        (None, True),
        ("codes", False),
        ("basis", False),
        ("spec", False),
        ("posts", False),
        ("per_day", False),
        ("percentages", False),
        ("days", False),
    ],
)
def test_direct_valuation_and_prerequisites(
    missing: str | None, additional_day: bool
) -> None:
    """Each former holiday pays four hours at 10.40 printed plus 1.125 an hour."""
    injury = WorkInjuryEvent(date(2026, 11, 3), date(2026, 11, 4))
    ctx = _november_context(*((injury,) if missing is None else ()))
    full = MonthlyPayChain(
        Decimal(1800),
        Decimal(50),
        (
            (
                Allowance(
                    code="qualified",
                    description="Qualified hourly allowance",
                    monthly=_series("0"),
                    hourly=_series("1.125"),
                    hourly_percentage_bases=("RIPOSI_ANNUI",),
                ),
                Decimal(0),
            ),
            (
                Allowance(
                    code="other",
                    description="Other hourly allowance",
                    monthly=_series("0"),
                    hourly=_series("5"),
                ),
                Decimal(0),
            ),
        ),
    )
    basis = HourlyBasis(Decimal(80), Decimal("86.5"), in_cents=())
    ctx = replace(
        ctx,
        full_time_chain=full,
        proration=replace(
            ctx.proration,
            hourly=None if missing == "basis" else basis,
            idle=missing == "posts",
        ),
    )
    if missing == "codes":
        ctx = _with_codes(ctx)
    if missing == "days":
        ctx = _with_codes(ctx, "10-31")
    if additional_day:
        ctx = _with_codes(ctx, "11-04", "11-06")
    if missing in {None, "spec", "per_day", "percentages"}:
        ccnl = ctx.contract.ccnl
        spec = ccnl.parameters.hourly_pay
        assert spec is not None
        if missing == "per_day":
            spec = spec.model_copy(
                update={
                    "holiday_hours": None,
                    "holiday_hours_by_level": {},
                    "holiday_hours_by_week": {},
                }
            )
        elif missing == "percentages":
            spec = spec.model_copy(update={"percentages": ()})
        elif missing is None:
            spec = spec.model_copy(
                update={
                    "holiday_hours": None,
                    "holiday_hours_by_level": {"3": Decimal(8)},
                }
            )
        params = ccnl.parameters.model_copy(
            update={"hourly_pay": None if missing == "spec" else spec}
        )
        ctx = replace(
            ctx,
            contract=replace(
                ctx.contract, ccnl=ccnl.model_copy(update={"parameters": params})
            ),
        )
    count = Decimal(2 if additional_day else 1)
    expected_amount = Decimal("46.10") * count
    expected_days = "2026-11-04,2026-11-06" if additional_day else "2026-11-04"

    result = services.former_holidays_by_the_hour(ctx)

    if missing is not None:
        assert result == SundayHoliday()
        return
    (item,) = result.items
    (entry,) = result.entries
    (decision,) = result.decisions
    expected_id = f"former_holiday_{ctx.run_id}"
    assert item.item_id == entry.pay_item_id == expected_id
    assert (item.quantity, item.amount, result.amount) == (
        count,
        expected_amount,
        expected_amount,
    )
    assert (decision.rule, decision.rule_version, decision.reason_code) == (
        "law/sunday-holiday:l260-1949-art5",
        "2026",
        "former_holiday_by_the_hour",
    )
    assert dict(decision.inputs) == {"days": expected_days, "hours": Decimal(4) * count}
    assert decision.amount == expected_amount


@pytest.mark.parametrize(
    ("codes", "recall", "employment", "expected"),
    [
        pytest.param(
            ("11-01", "11-04"),
            (MilitaryRecallEvent(date(2026, 10, 30), date(2026, 11, 1)),),
            None,
            date(2026, 11, 4),
            id="suspension-on-first-day",
        ),
        pytest.param(
            ("11-04", "11-06"),
            (),
            EmploymentPeriod(date(2026, 11, 5)),
            date(2026, 11, 6),
            id="employment-starts-between-holidays",
        ),
    ],
)
def test_due_dates_exclude_suspensions_and_days_before_hire(
    codes: tuple[str, ...],
    recall: tuple[MilitaryRecallEvent, ...],
    employment: EmploymentPeriod | None,
    expected: date,
) -> None:
    """A former holiday is due only during employment and outside a recall."""
    ctx = _november_context(*recall, employment=employment)

    assert services._due(ctx, codes) == [expected]


def test_a_missing_divisor_is_scoped_to_the_salary_table() -> None:
    """The November 2 divisor does not price the hours from November 1."""
    ctx = _november_context()
    ccnl = ctx.contract.ccnl
    divisor = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 11, 2), valid_until=None, value=Decimal(173)
            ),
        )
    )
    params = ccnl.parameters.model_copy(update={"hourly_divisor": divisor})
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"parameters": params})
        ),
    )
    with pytest.raises(MissingRuleError) as caught:
        services.former_holidays_by_the_hour(ctx)
    assert (caught.value.ruleset, caught.value.feature, caught.value.as_of) == (
        "edilizia-ance",
        "base_salary",
        date(2026, 11, 1),
    )
