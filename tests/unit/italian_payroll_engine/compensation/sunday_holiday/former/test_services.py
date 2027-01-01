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
from italian_payroll_engine.compensation.sunday_holiday.rules import clause_of
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req
from tests.unit.italian_payroll_engine.compensation.allowance.hourly import (
    test_hourly as hourly_cases,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )
    from italian_payroll_engine.period.context.services import RunContext


def _codes(monkeypatch: pytest.MonkeyPatch, *codes: str) -> None:
    own = clause_of

    def clause(ctx: RunContext) -> SundayHolidayPay | None:
        found = own(ctx)
        assert found is not None
        return found.model_copy(update={"former_days_by_hour": codes})

    monkeypatch.setattr(services, "clause_of", clause)


@pytest.mark.parametrize(
    "missing",
    [None, "codes", "basis", "spec", "posts", "per_day", "percentages", "days"],
)
def test_direct_valuation_and_prerequisites(
    missing: str | None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Half-time: four hours at 10.40 printed plus 1.125 an hour pays 46.10."""
    request = replace(
        _req(11, slug="edilizia-ance", level="3"),
        ordinary_hours_worked=ContributableHours(Decimal(80)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    full = MonthlyPayChain(
        Decimal(1800),
        Decimal(50),
        (
            (
                Allowance(
                    code="qualified",
                    description="Qualified hourly allowance",
                    monthly=hourly_cases._series("0"),
                    hourly=hourly_cases._series("1.125"),
                    hourly_percentage_bases=("RIPOSI_ANNUI",),
                ),
                Decimal(0),
            ),
            (
                Allowance(
                    code="other",
                    description="Other hourly allowance",
                    monthly=hourly_cases._series("0"),
                    hourly=hourly_cases._series("5"),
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
        _codes(monkeypatch)
    if missing == "days":
        _codes(monkeypatch, "10-31")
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
    if missing is None:
        injury = WorkInjuryEvent(date(2026, 11, 3), date(2026, 11, 4))
        ctx = replace(ctx, request=replace(ctx.request, events=(injury,)))
    result = services.former_holidays_by_the_hour(ctx)
    if missing is not None:
        assert result == SundayHoliday()
        return
    (item,) = result.items
    (decision,) = result.decisions
    assert (item.quantity, item.amount, result.amount) == (
        Decimal(1),
        Decimal("46.10"),
        Decimal("46.10"),
    )
    assert (decision.rule, decision.rule_version, decision.reason_code) == (
        "law/sunday-holiday:l260-1949-art5",
        "2026",
        "former_holiday_by_the_hour",
    )
    assert dict(decision.inputs) == {"days": "2026-11-04", "hours": Decimal(4)}
    assert decision.amount == Decimal("46.10")


def test_a_missing_divisor_is_scoped_to_the_salary_table() -> None:
    """The November 2 divisor does not price the hours from November 1."""
    request = replace(
        _req(11, slug="edilizia-ance", level="3"),
        ordinary_hours_worked=ContributableHours(Decimal(80)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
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
