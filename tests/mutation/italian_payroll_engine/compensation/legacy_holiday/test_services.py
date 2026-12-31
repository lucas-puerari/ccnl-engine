"""Hand oracles for the two distinct Confapi former-worker clauses.

For level 5 in May 2026, EUR (2,195.87 + EDR 10.33) / 173 x 80/60 = EUR
17.00 (art. 38: the hourly pay counts the monthly compensi) for the single
Friday holiday (1 May), or EUR 12.00 after a EUR 5 company
holiday payment. December 2026 has two weekday holidays (8 and 25
December), so the same formula applies twice using the June 2026 pay.
January 2029 has Monday New Year and Saturday Epiphany: EUR (2,345.87 +
10.33) / 173 x (80/60) x 2 = EUR 36.32. The former Part One worker receives
11h10 only in December 2026: EUR 2,256.20 / 173 x 670/60 = EUR 145.63,
not twelve monthly instalments.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.legacy_holiday import services
from italian_payroll_engine.compensation.legacy_holiday.services import (
    _annual,
    _holiday,
    _holiday_count,
    legacy_holiday_payment,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.pay_item.treatment.models import EventTreatment
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.legacy_holiday.models import (
        LegacyHolidayPayment,
    )
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult


def _result(
    year: int,
    month: int,
    roles: frozenset[str] | None,
    offset: Decimal | None = Decimal(0),
    hired: date = date(2025, 1, 1),
    ended: date | None = None,
    patron: str | None = None,
    termination: bool = False,
    elements: Decimal | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=(
                PayrollRun(RunKind.TERMINATION, month, year)
                if termination
                else PayrollRun.regular(year, month)
            ),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="metalmeccanico-confapi",
                level_code="5",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, ended),
                roles=roles,
                holiday_company_offset=offset,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), patron_saint_day=patron),
            facts=PeriodFacts(hourly_pay_elements=elements),
        )
    )


def _payment(result: PeriodResult, code: str) -> Decimal:
    return sum(
        (
            i.amount
            for i in result.pay_items
            if isinstance(i, FixedAllowanceEarning) and i.item_id.startswith(code)
        ),
        Decimal(0),
    )


def test_weekday_holiday_and_company_absorption() -> None:
    """May 2026: one Friday, EUR 17.00 gross; EUR 5 offset leaves 12.00."""
    roles = frozenset({"former_legal_operaio"})
    assert _payment(_result(2026, 5, roles), "former_operaio_holidays") == Decimal(
        "17.00"
    )
    assert _payment(
        _result(2026, 5, roles, Decimal(5)), "former_operaio_holidays"
    ) == Decimal("12.00")
    assert (
        _payment(_result(2026, 5, roles, Decimal(20)), "former_operaio_holidays") == 0
    )
    assert _payment(_result(2026, 3, roles), "former_operaio_holidays") == 0
    assert _payment(_result(2026, 5, frozenset()), "former_operaio_holidays") == 0
    assert _payment(_result(2026, 12, roles), "former_operaio_holidays") == Decimal(
        "34.78"
    )


def _count(
    year: int,
    month: int,
    period: EmploymentPeriod | None = None,
    patron: str | None = None,
) -> int:
    context = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                period_id=SimpleNamespace(year=year, month=month),
                employment_period=period,
                employer=SimpleNamespace(patron_saint_day=patron),
            ),
            repo=SimpleNamespace(load_national_holidays=load_national_holidays),
        ),
    )
    return _holiday_count(context)


def test_weekend_epiphany_counts_in_january() -> None:
    """January 2029: Monday New Year plus Saturday Epiphany, two 80m quotas."""
    assert _count(2029, 1) == 2


def test_new_holiday_and_service_boundaries() -> None:
    """4 October starts in 2026; December 25 falls after service ends on 24."""
    assert _count(2025, 10) == 0
    assert (
        _count(2026, 12, EmploymentPeriod(date(2026, 12, 1), date(2026, 12, 24))) == 1
    )
    assert _count(2026, 5, EmploymentPeriod(date(2026, 5, 2), None)) == 0


def test_november_fourth_is_not_a_weekday_holiday_supplement() -> None:
    """The separate first-Sunday-of-November quota has no 80-minute supplement."""
    context = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                period_id=SimpleNamespace(year=2026, month=11),
                employment_period=None,
                employer=SimpleNamespace(patron_saint_day=None),
            ),
            repo=SimpleNamespace(
                load_national_holidays=lambda: SimpleNamespace(
                    holidays=(SimpleNamespace(day="11-04"),)
                )
            ),
        ),
    )
    assert _holiday_count(context) == 0
    # A skipped November commemoration must not stop the rest of the scan.
    raw = cast("SimpleNamespace", context)
    raw.request.period_id.year = 2027
    raw.repo.load_national_holidays = lambda: SimpleNamespace(
        holidays=(
            SimpleNamespace(day="11-04"),
            SimpleNamespace(day="11-01", on=lambda year: date(year, 11, 1)),
        )
    )
    assert _holiday_count(context) == 1


@pytest.mark.census("metalmeccanico-confapi")
def test_annual_december_only() -> None:
    """December 2026: EUR 2,256.20 / 173 x 670/60 = EUR 145.63."""
    roles = frozenset({"former_part_one_2008"})
    old = date(2008, 12, 1)
    december = _result(2026, 12, roles, hired=old)
    assert _payment(december, "former_part_one_annual") == Decimal("145.63")
    assert _payment(_result(2026, 11, roles, hired=old), "former_part_one_annual") == 0
    assert _payment(_result(2026, 12, roles), "former_part_one_annual") == 0
    assert (
        _payment(
            _result(2026, 12, frozenset({"former_legal_operaio"}), hired=old),
            "former_part_one_annual",
        )
        == 0
    )
    assert any(i.fact == "roles" for i in _result(2026, 12, None, hired=old).issues)


def test_annual_before_start_and_without_a_stated_service_period() -> None:
    """No annual before 2009, and an explicit noncohort role excludes pay."""
    clause = cast("LegacyHolidayPayment", object())
    for year in (2008, 2026):
        context = cast(
            "RunContext",
            SimpleNamespace(
                request=SimpleNamespace(
                    period_id=SimpleNamespace(year=year, month=12),
                    employment_period=None,
                    roles=frozenset(),
                ),
            ),
        )
        assert not _annual(context, clause, Decimal(1)).items


def test_direct_request_rejects_negative_company_offset() -> None:
    """A negative EUR 5 cannot turn a EUR 17.00 holiday into EUR 22.00."""
    base = PeriodInput(
        run=PayrollRun.regular(2026, 5),
        payment_date=date(2026, 5, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-confapi",
            level_code="5",
            contract_type=Permanent(),
            holiday_company_offset=Decimal(0),
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        facts=PeriodFacts(),
    ).calculation_request()
    assert isinstance(base, PeriodCalculationRequest)
    with pytest.raises(InvalidInputError, match="holiday_company_offset"):
        replace(base, holiday_company_offset=Decimal(-5))


def test_pre_2009_holiday_has_no_extra_hours() -> None:
    """December 2008 holiday hours are EUR 0 even at EUR 12 per hour."""
    context = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(period_id=SimpleNamespace(year=2008, month=12))
        ),
    )
    assert not _holiday(
        context, cast("LegacyHolidayPayment", object()), Decimal(12)
    ).items


def test_patron_holiday_within_service_and_not_double_counted() -> None:
    """June 2026 patron adds EUR 17.39 to the national EUR 17.39: EUR 34.78."""
    roles = frozenset({"former_legal_operaio"})
    assert _count(2026, 6, patron="06-24") == 2
    assert _count(2026, 6, patron="06-28") == 1
    assert _count(2026, 5, patron="05-01") == 1
    assert _count(2025, 2, patron="02-29") == 0
    assert _count(2026, 6, EmploymentPeriod(date(2026, 6, 25), None), "06-24") == 0
    assert _payment(
        _result(2026, 6, roles, patron="06-24"), "former_operaio_holidays"
    ) == Decimal("34.78")
    assert _payment(_result(2026, 6, roles), "former_operaio_holidays") == Decimal(
        "17.39"
    )


def test_standalone_termination_holiday_and_december_payment() -> None:
    """May 15 exit pays EUR 17.00; Dec 24 exit pays EUR 17.39 plus EUR 145.63."""
    worker = frozenset({"former_legal_operaio", "former_part_one_2008"})
    may = _result(
        2026,
        5,
        worker,
        hired=date(2008, 1, 1),
        ended=date(2026, 5, 15),
        termination=True,
    )
    assert _payment(may, "former_operaio_holidays") == Decimal("17.00")
    assert _payment(may, "former_part_one_annual") == 0
    december = _result(
        2026,
        12,
        worker,
        hired=date(2008, 1, 1),
        ended=date(2026, 12, 24),
        termination=True,
    )
    assert _payment(december, "former_operaio_holidays") == Decimal("17.39")
    assert _payment(december, "former_part_one_annual") == Decimal("145.63")
    before = _result(
        2026,
        11,
        worker,
        hired=date(2008, 1, 1),
        ended=date(2026, 11, 30),
        termination=True,
    )
    assert _payment(before, "former_part_one_annual") == 0


def test_unstated_offset_pays_in_full_with_a_notice() -> None:
    """May 2026, one Friday: EUR 17.00 paid, the offset a non-blocking notice."""
    roles = frozenset({"former_legal_operaio"})
    result = _result(2026, 5, roles, None)
    assert _payment(result, "former_operaio_holidays") == Decimal("17.00")
    assert not any(
        i.fact == "holiday_company_offset" for i in _result(2026, 3, roles, None).issues
    )
    (notice,) = (i for i in result.issues if i.fact == "holiday_company_offset")
    assert notice.code == "legacy_holiday_company_offset_unstated"
    assert notice.blocks is False


def test_stated_hourly_elements_raise_the_hour() -> None:
    """May 2026: ((2195.87 + 10.33) / 173 + 1.50) x 4 / 3 = 19.00 in place of 17.00."""
    result = _result(
        2026, 5, frozenset({"former_legal_operaio"}), elements=Decimal("1.50")
    )
    assert _payment(result, "former_operaio_holidays") == Decimal("19.00")


def _pricing_context(
    year: int, month: int, *, roles: frozenset[str] | None = None
) -> RunContext:
    ccnl = load_ccnl("metalmeccanico-confapi")
    payment = date(year, month, 27)
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                period_id=SimpleNamespace(year=year, month=month),
                roles=roles,
                employment_period=EmploymentPeriod(date(2008, 12, 31)),
                hourly_pay_elements=None,
                holiday_company_offset=Decimal(0),
                employer=SimpleNamespace(patron_saint_day=None),
            ),
            contract=SimpleNamespace(ccnl=ccnl, tctx=SimpleNamespace(payment=payment)),
            repo=SimpleNamespace(load_national_holidays=load_national_holidays),
            resolver=bundled_policies(),
            policy_context=PolicyContext(year=2026, as_of=date(2026, 1, 1)),
            cp=CompetencePeriod(year=year, month=month),
            run_id=f"{year}_{month}",
            run_kind=RunKind.REGULAR,
        ),
    )


@pytest.mark.parametrize(
    ("month", "code", "hours", "expected"),
    [
        (1, "former_operaio_holidays", "2", 48),
        (12, "former_part_one_annual", "11", 132),
    ],
)
def test_first_payable_year_and_inclusive_hire_cutoff(
    month: int, code: str, hours: str, expected: int
) -> None:
    """At EUR 12/hour, two 2-hour holidays or an 11-hour annual payment."""
    roles = frozenset({"former_legal_operaio", "former_part_one_2008"})
    ctx = _pricing_context(2009, month, roles=roles)
    work = ctx.contract.ccnl.work_rules
    assert work is not None
    clause = work.legacy_holiday_payment
    assert clause is not None
    if month == 1:
        paid = _holiday(
            ctx,
            clause.model_copy(update={"holiday_hours": Decimal(hours)}),
            Decimal(12),
        )
        quantity, article = 2, "32"
    else:
        paid = _annual(
            ctx, clause.model_copy(update={"annual_hours": Decimal(hours)}), Decimal(12)
        )
        quantity, article = 1, "38"
    (item,) = paid.items
    (entry,) = paid.entries
    assert item.item_id.startswith(code)
    assert (item.quantity, item.amount, item.source) == (
        Decimal(quantity),
        Decimal(expected),
        f"CCNL Art. {article}",
    )
    assert entry.policy_decision_id is not None


@pytest.mark.parametrize(
    ("national", "patron", "expected"),
    [
        (date(2029, 1, 6), None, 1),
        (date(2026, 1, 2), "01-02", 1),
        (date(2026, 1, 3), "01-03", 0),
    ],
)
def test_holidays_on_a_single_employed_day(
    national: date, patron: str | None, expected: int
) -> None:
    """An eligible day counts as both ends of a one-day employment."""
    assert (
        _count(
            national.year, national.month, EmploymentPeriod(national, national), patron
        )
        == expected
    )


def test_missing_cohort_is_a_salary_blocker() -> None:
    """January 2009 has eligible holidays; an unstated cohort blocks their pay."""
    ctx = _pricing_context(2009, 1)
    work = ctx.contract.ccnl.work_rules
    assert work is not None
    clause = work.legacy_holiday_payment
    assert clause is not None
    (issue,) = _holiday(ctx, clause, Decimal(12)).issues
    assert (issue.capability, issue.fact, issue.status, issue.cause, issue.blocks) == (
        "base_salary",
        "roles",
        CalculationStatus.INCOMPLETE,
        IssueCause.FACT,
        True,
    )


@pytest.mark.parametrize(
    ("treatment", "expected"),
    [
        (EventTreatment(True, False, True), (17, 0, 17)),
        (EventTreatment(False, True, False), (0, 17, 0)),
    ],
)
def test_posting_uses_each_policy_base_independently(
    monkeypatch: pytest.MonkeyPatch,
    treatment: EventTreatment,
    expected: tuple[int, int, int],
) -> None:
    """The EUR 17 earning enters only the bases that the policy selects."""
    monkeypatch.setattr(
        services, "_treatment_from_resolution", lambda _resolution: treatment
    )
    ctx = _pricing_context(2026, 5)
    result = services._pay(ctx, "former_operaio_holidays", Decimal(1), Decimal(17))
    assert (result.inps_base, result.tfr_base, result.irpef_base) == tuple(
        map(Decimal, expected)
    )
    assert (
        services._pay(ctx, "former_operaio_holidays", Decimal(1), Decimal(0)).items
        == ()
    )


@pytest.mark.parametrize("extra", [False, True])
def test_no_monthly_legacy_settlement_without_rules_or_on_an_extra_run(
    *, extra: bool
) -> None:
    """An extra-month run or a missing work section reads no hourly divisor."""
    ctx = _pricing_context(2026, 5)
    raw = cast("SimpleNamespace", ctx)
    if extra:
        raw.run_kind = RunKind.THIRTEENTH
    else:
        raw.contract.ccnl = ctx.contract.ccnl.model_copy(update={"work_rules": None})
    assert legacy_holiday_payment(ctx) == ()
