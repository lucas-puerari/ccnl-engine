"""Which workers a health fund covers: contract, fixed-term length, hours."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.fund.contractual.policies import falls_short
from italian_payroll_engine.fund.health.coverage.rules import excluded as _excluded
from italian_payroll_engine.fund.health.models import ContractualFund
from italian_payroll_engine.fund.health.rules import (
    _counted,
    event_cassa_share,
    fund_rate_base,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ONE = {"periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "1"}]}
_PROVENANCE = {"status": "assumed", "location": None, "note": "test"}


def _fund(**fields: object) -> ContractualFund:
    return ContractualFund.model_validate({
        "code": "fund",
        "description": "fund",
        "employer": {"monthly": _ONE},
        "provenance": _PROVENANCE,
        **fields,
    })


def _ctx(
    contract: object,
    ends: date | None = None,
    hours: int | None = None,
    probation: date | None = None,
    competence: date = date(2026, 3, 1),
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                employer=SimpleNamespace(subsector=None),
                contract_type=contract,
                employment_period=EmploymentPeriod(
                    date(2026, 1, 15), ends, probation_until=probation
                ),
                weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
                fund_opt_ins=None,
            ),
            contract=SimpleNamespace(tctx=SimpleNamespace(competence=competence)),
        ),
    )


@pytest.mark.parametrize(
    ("ends", "out"),
    [(date(2027, 1, 13), True), (date(2027, 1, 14), False), (None, False)],
)
def test_a_fixed_term_must_reach_the_months(ends: date | None, out: bool) -> None:
    """Twelve months from 15 January end on 14 January, the last day of work."""
    fund = _fund(minimum_fixed_term_months=12)
    assert excluded(fund, _ctx(FixedTerm(renewals=0), ends)) is out


@pytest.mark.parametrize(
    ("ends", "out"),
    [(date(2027, 1, 14), True), (date(2027, 1, 15), False), (None, False)],
)
def test_a_fund_of_more_than_the_months_leaves_out_exactly_those(
    ends: date | None, out: bool
) -> None:
    """'Superiore a 12 mesi': a day more than the twelve months."""
    fund = _fund(minimum_fixed_term_months=12, fixed_term_over_months=True)
    assert excluded(fund, _ctx(FixedTerm(renewals=0), ends)) is out


def excluded(fund: ContractualFund, ctx: RunContext) -> bool:
    """Read the request and the day of a run.

    Returns:
        Whether the fund leaves the worker out.
    """
    return _excluded(fund, ctx.request, ctx.contract.tctx.competence)


@pytest.mark.parametrize("alone", [True, False])
def test_the_length_first_agreed_binds_only_where_the_fund_says_so(alone: bool) -> None:
    """Two months made twelve: short for a fund of the first term alone."""
    contract = FixedTerm(renewals=0, first_term_ends_on=date(2026, 3, 14))
    fund = _fund(minimum_fixed_term_months=12, first_term_alone=alone)

    assert excluded(fund, _ctx(contract, date(2027, 1, 14))) is alone
    assert excluded(fund, _ctx(contract)) is alone
    assert excluded(fund, _ctx(FixedTerm(renewals=0), date(2027, 1, 14))) is False


def test_the_length_binds_only_a_fixed_term() -> None:
    """A permanent contract with a stated end is not measured."""
    fund = _fund(minimum_fixed_term_months=12)
    assert excluded(fund, _ctx(Permanent(), date(2026, 3, 1))) is False


@pytest.mark.parametrize(("hours", "out"), [(18, True), (19, False), (None, False)])
def test_short_part_time_is_left_out(hours: int | None, out: bool) -> None:
    """Below the weekly hours the worker is not covered; full time is."""
    fund = _fund(minimum_weekly_hours="19")
    assert excluded(fund, _ctx(Permanent(), hours=hours)) is out


def test_a_permanent_only_fund_leaves_out_a_fixed_term() -> None:
    """The contract check comes first."""
    assert excluded(_fund(permanent_only=True), _ctx(FixedTerm(renewals=0))) is True


@pytest.mark.parametrize(
    ("start", "last", "months"),
    [
        (date(2026, 1, 1), date(2026, 12, 31), 12),
        (date(2026, 1, 15), date(2027, 1, 14), 12),
        (date(2026, 4, 1), date(2026, 12, 31), 9),
        (date(2026, 1, 28), date(2026, 2, 27), 1),
        (date(2026, 1, 29), date(2026, 2, 28), 1),
        (date(2026, 1, 31), date(2026, 2, 28), 1),
        (date(2028, 1, 31), date(2028, 2, 29), 1),
        (date(2026, 10, 31), date(2026, 11, 30), 1),
        (date(2026, 11, 30), date(2027, 2, 28), 3),
        (date(2026, 12, 1), date(2026, 12, 31), 1),
    ],
    ids=str,
)
def test_the_months_end_on_the_day_before_that_of_the_start(
    start: date, last: date, months: int
) -> None:
    """A term to ``last`` is exactly the months, a day less is short of them."""
    day = timedelta(days=1)

    assert falls_short(start, last - day, months, over=False) is True
    assert falls_short(start, last, months, over=False) is False
    assert falls_short(start, last, months, over=True) is True
    assert falls_short(start, last + day, months, over=True) is False


@pytest.mark.parametrize(
    ("excludes", "probation", "out"),
    [
        (True, date(2026, 3, 1), True),
        (True, date(2026, 2, 28), False),
        (True, None, False),
        (False, date(2026, 3, 31), False),
    ],
)
def test_a_month_starting_in_probation_is_left_out(
    excludes: bool, probation: date | None, out: bool
) -> None:
    """March is left out when the probation reaches its first day."""
    fund = _fund(excludes_probation=excludes)
    assert excluded(fund, _ctx(Permanent(), probation=probation)) is out


def _building_context(
    hours: int,
    *,
    holidays: PaidHolidayDays | None = None,
    province: str | None = None,
    individual: tuple[IndividualElement, ...] = (),
    category: WorkerCategory = WorkerCategory.OPERAIO,
) -> RunContext:
    """Resolve a January level-one building worker against the bundled tables.

    Returns:
        The run context, without calculating a payslip.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        ccnl_id=(
            "edilizia-ance-impiegati"
            if category is WorkerCategory.IMPIEGATO
            else "edilizia-ance"
        ),
        level_code="1",
        category=category,
        period_id=PeriodId(2026, 1),
        payment_date=date(2026, 1, 27),
        ordinary_hours_worked=ContributableHours(Decimal(hours)),
        paid_holiday_days=holidays,
        work_province=province,
        individual_elements=individual,
    )
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize(
    ("rate_individual", "individual_pay"), [(False, 0), (True, 50)]
)
def test_minimum_base_reads_individual_elements_only_when_requested(
    rate_individual: bool, individual_pay: int
) -> None:
    """Only the named contingenza and, if requested, the €50 superminimo count."""
    ctx = _building_context(
        173, individual=(IndividualElement("superminimo", Decimal(50)),)
    )
    fund = _fund(
        rate_allowances=frozenset({"CONTINGENZA"}), rate_individual=rate_individual
    )
    # Allegato A pays the printed hourly minimum and contingenza at €6.17 and €2.96.
    expected = (Decimal("6.17") + Decimal("2.96")) * 173 + individual_pay
    assert fund_rate_base(ctx, fund, ratei=False) == expected


def test_no_counted_allowances_returns_monetary_zero() -> None:
    """An empty selection still has a Decimal subtotal."""
    ctx = _building_context(173)
    result = _counted(ctx, _fund(), ctx.chain)
    assert isinstance(result, Decimal)
    assert result == Decimal(0)


@pytest.mark.parametrize(
    ("hours", "holidays", "floor_applies"),
    [(119, None, True), (112, PaidHolidayDays(1), False)],
    ids=["one-hour-short", "holiday-reaches-120"],
)
def test_minimum_hours_count_paid_holidays_towards_the_floor(
    hours: int, holidays: PaidHolidayDays | None, floor_applies: bool
) -> None:
    """Sanedil uses the unrounded floor only below 120 paid hours."""
    ctx = _building_context(hours, holidays=holidays)
    fund = next(
        f for f in ctx.contract.ccnl.parameters.health_funds if f.code == "sanedil"
    )
    if floor_applies:
        expected = (
            (Decimal("1067.36") + Decimal("512.87") + Decimal("10.33")) / 173 * 120
        )
    else:
        # Allegato A's printed hourly amounts: minimo, contingenza and EDR.
        expected = (Decimal("6.17") + Decimal("2.96") + Decimal("0.06")) * 120
    assert fund_rate_base(ctx, fund, ratei=False) == expected


def test_the_floor_adds_the_named_provincial_hourly_rate_only() -> None:
    """Bergamo adds €1.12 ITS per hour to Sanedil, not the €0.20 EVR."""
    ctx = _building_context(100, province="IT-BG")
    fund = next(
        f for f in ctx.contract.ccnl.parameters.health_funds if f.code == "sanedil"
    )
    expected = (Decimal("1590.56") / 173 + Decimal("1.12")) * 120
    assert fund_rate_base(ctx, fund, ratei=False) == expected


@pytest.mark.parametrize(
    ("category", "share"),
    [(WorkerCategory.OPERAIO, "0.15"), (WorkerCategory.IMPIEGATO, "0")],
)
def test_an_event_enters_the_cassa_edile_base_only_for_an_operaio(
    category: WorkerCategory, share: str
) -> None:
    """L. 153/1969 art. 12 c. 6: 15% for an enrolled worker, zero otherwise."""
    assert event_cassa_share(_building_context(173, category=category)) == Decimal(
        share
    )


def test_monthly_pay_includes_supplements_paid_by_the_hour() -> None:
    """Add ANCE's 4.95% and 18.5%, rounded separately, to cash pay."""
    ctx = _building_context(173)
    ctx = replace(ctx, chain=replace(ctx.chain, seniority=Decimal(50)))
    # The percentage base uses the printed minimum and contingenza, not EDR.
    base = (Decimal("6.17") + Decimal("2.96")) * 173
    expected = base + Decimal("0.06") * 173 + 50
    expected += (base * Decimal("0.0495")).quantize(Decimal("0.01"))
    expected += (base * Decimal("0.185")).quantize(Decimal("0.01"))
    assert fund_rate_base(ctx, _fund(rate_base="monthly_pay"), ratei=False) == expected
