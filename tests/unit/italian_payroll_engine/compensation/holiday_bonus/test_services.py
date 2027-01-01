"""The base of the gratifica feriale and the validation of its clause."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.holiday_bonus import services
from italian_payroll_engine.compensation.holiday_bonus.models import HolidayBonus
from italian_payroll_engine.compensation.holiday_bonus.rules import (
    bonus_base,
    covers,
    schedule,
)
from italian_payroll_engine.compensation.holiday_bonus.services import (
    HolidayBonusSettlement,
    _accrual,
    _yearly,
    bonus_needs_roles,
    holiday_bonus,
    pays_month,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.days.rules import PlanAccrualDays
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_PROVENANCE = RuleProvenance(status=ProvenanceStatus.MISSING, note="test")


def _allowance(code: str) -> Allowance:
    return Allowance.model_validate({
        "code": code,
        "description": code,
        "monthly": {
            "periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "1"}]
        },
    })


def _clause(**changes: object) -> HolidayBonus:
    fields = {
        "rate": Decimal("0.12"),
        "base_allowances": ("IPO",),
        "payment_month": 7,
        "provenance": _PROVENANCE,
    }
    return HolidayBonus.model_validate({**fields, **changes})


def test_base_is_the_minimo_and_the_listed_allowances() -> None:
    """The seniority and an allowance not listed stay out."""
    chain = MonthlyPayChain(
        base=Decimal("2000.00"),
        seniority=Decimal("50.00"),
        allowances=(
            (_allowance("IPO"), Decimal("120.00")),
            (_allowance("SUPERMINIMO"), Decimal("300.00")),
        ),
    )
    assert bonus_base(chain, _clause()) == Decimal("2120.00")
    assert bonus_base(chain, _clause(base_allowances=())) == Decimal("2000.00")


@pytest.mark.parametrize(
    "changes",
    [
        {"rate": Decimal(0)},
        {"rate": Decimal("1.01")},
        {"payment_month": 1},
        {"payment_month": 13},
        {"extra": True},
        {"minutes": 670},
        {"rate": None},
        {"rate": None, "minutes": 0},
        {"calendar_year": True},
    ],
    ids=[
        "zero-rate",
        "rate-above-one",
        "january",
        "month-13",
        "unknown-field",
        "rate-and-minutes",
        "no-measure",
        "zero-minutes",
        "calendar-year-in-july",
    ],
)
def test_clause_rejects_invalid_values(changes: dict[str, object]) -> None:
    """A rate in (0, 1] and a payment month from February to December."""
    with pytest.raises(ValidationError):
        _clause(**changes)


def test_clause_accepts_the_bounds() -> None:
    """A whole month's pay in February or December is valid."""
    assert _clause(rate=Decimal(1), payment_month=2).payment_month == 2
    assert _clause(payment_month=12).rate == Decimal("0.12")


_CUTOFF = date(2008, 12, 31)
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("started", "category", "roles", "covered", "asked"),
    [
        (_CUTOFF, _OPERAIO, None, True, False),
        (date(2009, 1, 1), _OPERAIO, None, False, False),
        (None, _OPERAIO, None, False, False),
        (_CUTOFF, _IMPIEGATO, None, False, True),
        (_CUTOFF, _IMPIEGATO, frozenset({"was_operaio"}), True, True),
        (_CUTOFF, _IMPIEGATO, frozenset({"other"}), False, True),
        (date(2009, 1, 1), _IMPIEGATO, None, False, False),
    ],
    ids=["last-day", "day-after", "no-date", "outside", "role", "other-role", "young"],
)
def test_the_cohort_of_a_bonus(
    started: date | None,
    category: WorkerCategory,
    roles: frozenset[str] | None,
    covered: bool,
    asked: bool,
) -> None:
    """In service on the day, of the category or with the role that stands for it."""
    clause = _clause(in_service_on=_CUTOFF, categories=(_OPERAIO,), role="was_operaio")
    assert clause.covers(started, category, roles) is covered
    assert clause.needs_roles(started, category) is asked


def test_a_bonus_without_a_cohort_covers_everyone() -> None:
    """No day, no category and no role: hire date and roles do not matter."""
    assert _clause().covers(None, None, None)
    assert not _clause().needs_roles(None, None)


def test_the_window_of_a_bonus() -> None:
    """July pays July to June; a bonus of the calendar year January to December."""
    july = schedule(_clause())
    assert (july.accrual_window_start_month, july.payment_month) == (7, 6)
    december = schedule(_clause(payment_month=12, calendar_year=True))
    assert (december.accrual_window_start_month, december.payment_month) == (1, 12)


def _context(
    month: int,
    period: EmploymentPeriod | None,
    clause: HolidayBonus | None,
    kind: RunKind = RunKind.REGULAR,
    *,
    closed: bool = False,
    plan: PlanAccrualDays | None = None,
) -> RunContext:
    """Set up a 1000.50 monthly base and the chosen accrual period.

    Returns:
        The run context with a controlled bonus clause.
    """
    request = _req(month, category=WorkerCategory.IMPIEGATO, level="C3")
    ctx = build_context(request, BundledKnowledgeRepository(), bundled_policies())
    state = ctx.request.opening_state
    if closed:
        regular = PayrollRun.regular(2026, month).identifier
        state = replace(
            state, accrual=replace(state.accrual, competence_runs=(regular,))
        )
    request = replace(
        ctx.request,
        employment_period=period,
        opening_state=state,
        plan_accrual_days=plan,
    )
    ccnl = ctx.contract.ccnl
    params = ccnl.parameters.model_copy(update={"holiday_bonus": clause})
    ccnl = ccnl.model_copy(update={"parameters": params, "ruleset": None})
    return replace(
        ctx,
        request=request,
        contract=replace(ctx.contract, ccnl=ccnl),
        payment=replace(ctx.payment, run_id=replace(ctx.payment.run_id, kind=kind)),
        regular_chain=MonthlyPayChain(Decimal("1000.50"), Decimal(5), ()),
    )


@pytest.mark.parametrize(
    ("kind", "closed", "expected"),
    [
        (RunKind.REGULAR, True, True),
        (RunKind.TERMINATION, False, True),
        (RunKind.TERMINATION, True, False),
        (RunKind.THIRTEENTH, False, False),
    ],
)
def test_which_run_pays_the_month(
    kind: RunKind, *, closed: bool, expected: bool
) -> None:
    """The termination run pays only if regular payroll has not closed it."""
    assert pays_month(_context(7, None, None, kind, closed=closed)) is expected


def test_the_payment_months_extra_run_does_not_pay_the_holiday_bonus() -> None:
    """Ceramica's July gratifica belongs to the ordinary run, not the extra month."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 7),
        payment_date=date(2026, 7, 27),
        run=PayrollRun.thirteenth(2026, 7),
        ccnl_id="ceramica-industria-confindustria",
        level_code="C1",
        employment_period=EmploymentPeriod(date(2000, 1, 1)),
        category=WorkerCategory.OPERAIO,
    )
    ctx = build_context(request, BundledKnowledgeRepository(), bundled_policies())

    found = holiday_bonus(ctx)

    assert found == HolidayBonusSettlement()


@pytest.mark.parametrize(
    ("period", "month", "expected"),
    [
        (EmploymentPeriod(_CUTOFF), 7, True),
        (EmploymentPeriod(_CUTOFF), 6, False),
        (EmploymentPeriod(date(2009, 1, 1)), 7, False),
    ],
)
def test_roles_are_material_when_the_bonus_is_due(
    period: EmploymentPeriod, month: int, *, expected: bool
) -> None:
    """An otherwise eligible employee needs the role in the payment month."""
    clause = _clause(in_service_on=_CUTOFF, categories=(_OPERAIO,), role="was_operaio")
    assert bonus_needs_roles(_context(month, period, clause), clause) is expected


@pytest.mark.parametrize(
    ("month", "period", "kind", "clause", "plan", "months", "amount", "status"),
    [
        (
            7,
            EmploymentPeriod(date(2026, 6, 1)),
            RunKind.REGULAR,
            _clause(),
            None,
            1,
            "10.01",
            CalculationStatus.FINAL,
        ),
        (
            7,
            EmploymentPeriod(date(2026, 7, 1)),
            RunKind.REGULAR,
            _clause(),
            None,
            0,
            "0",
            CalculationStatus.FINAL,
        ),
        (
            12,
            EmploymentPeriod(date(2026, 12, 1), date(2026, 12, 31)),
            RunKind.REGULAR,
            _clause(payment_month=12, calendar_year=True),
            None,
            1,
            "10.01",
            CalculationStatus.FINAL,
        ),
        (
            6,
            EmploymentPeriod(date(2026, 6, 1), date(2026, 6, 30)),
            RunKind.TERMINATION,
            _clause(),
            None,
            1,
            "10.01",
            CalculationStatus.FINAL,
        ),
        (
            7,
            EmploymentPeriod(date(2026, 6, 1), date(2026, 7, 31)),
            RunKind.TERMINATION,
            _clause(tfr_relevant=False),
            None,
            2,
            "20.01",
            CalculationStatus.FINAL,
        ),
        (
            7,
            EmploymentPeriod(date(2026, 5, 1)),
            RunKind.REGULAR,
            _clause(),
            PlanAccrualDays(
                frozenset(date(2026, 5, day) for day in range(1, 32)),
                frozenset(date(2026, 6, day) for day in range(1, 31)),
            ),
            1,
            "10.01",
            CalculationStatus.PROVISIONAL,
        ),
        (7, None, RunKind.REGULAR, None, None, 0, "0", CalculationStatus.FINAL),
        (
            7,
            None,
            RunKind.REGULAR,
            _clause(categories=(_OPERAIO,)),
            None,
            0,
            "0",
            CalculationStatus.FINAL,
        ),
    ],
)
def test_direct_bonus_posting(
    month: int,
    period: EmploymentPeriod | None,
    kind: RunKind,
    clause: HolidayBonus | None,
    plan: PlanAccrualDays | None,
    months: int,
    amount: str,
    status: CalculationStatus,
) -> None:
    """12% of 1000.50 is 120.06; one twelfth is 10.005 before rounding."""
    ctx = _context(month, period, clause, kind, plan=plan)
    result = holiday_bonus(ctx)
    if months == 0:
        assert result == HolidayBonusSettlement()
        return
    assert clause is not None
    assert result.amount == Decimal(amount)
    assert result.taxed == (True, clause.tfr_relevant, True)
    (item,) = result.items
    (entry,) = result.entries
    (decision,) = result.decisions
    assert item.item_id == f"holiday_bonus_{ctx.run_id}"
    assert item.quantity == months
    assert item.amount == Decimal(amount)
    assert entry.policy_decision_id is not None
    assert (entry.account, entry.pay_item_id, entry.amount) == (
        AccountKind.CASH_EARNINGS,
        item.item_id,
        Decimal(amount),
    )
    assert (decision.capability, decision.reason_code, decision.status) == (
        "base_salary",
        "holiday_bonus_paid",
        status,
    )
    assert (decision.rule, decision.rule_version) == (
        "ccnl/metalmeccanico-federmeccanica:parameters.holiday_bonus",
        "2026",
    )
    assert dict(decision.inputs) == {
        "months": str(months),
        "monthly": Decimal("1000.50"),
        "rate": "0.12",
    }
    assert decision.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("flags", "bases"),
    [((True, False, True), (17, 20, 37)), ((False, True, False), (10, 27, 30))],
)
def test_bonus_is_added_only_to_covered_bases(
    flags: tuple[bool, bool, bool], bases: tuple[int, int, int]
) -> None:
    """A 7 bonus follows its three independent treatment flags."""
    totals = _EventTotals(Decimal(10), Decimal(20), Decimal(30), *(Decimal(0),) * 4)
    ctx = _context(7, None, _clause())
    (decision,) = holiday_bonus(ctx).decisions
    totals = replace(totals, decisions=(decision,))
    settlement = HolidayBonusSettlement(
        amount=Decimal(7),
        taxed=flags,
        decisions=(replace(decision, amount=Decimal(7)),),
    )
    added = settlement.added_to(totals)
    assert (added.inps_base, added.tfr_base, added.irpef_base) == tuple(
        map(Decimal, bases)
    )
    assert added.decisions == (*totals.decisions, *settlement.decisions)


def test_seniority_supplies_the_cohort_when_roles_matter() -> None:
    """The role can unlock the award for a clerk, not for an eligible operator."""
    clause = _clause(in_service_on=_CUTOFF, categories=(_OPERAIO,), role="was_operaio")
    ctx = _context(7, None, clause)
    seniority = SeniorityFact.since(date(2008, 12, 1), SenioritySource.EMPLOYER_RECORDS)
    ctx = replace(ctx, request=replace(ctx.request, seniority=seniority))
    assert bonus_needs_roles(ctx, clause)
    assert not bonus_needs_roles(replace(ctx, worker_category=_OPERAIO), clause)


@pytest.mark.parametrize(
    ("start", "category", "roles", "expected"),
    [
        (_CUTOFF, _OPERAIO, frozenset(), True),
        (None, _IMPIEGATO, frozenset({"was_operaio"}), True),
        (date(2009, 1, 1), _OPERAIO, frozenset(), False),
    ],
)
def test_coverage_uses_the_explicit_hire_or_seniority_and_role(
    start: date | None, category: WorkerCategory, roles: frozenset[str], expected: bool
) -> None:
    """The hire overrides older seniority; a past-service role can qualify a clerk."""
    clause = _clause(in_service_on=_CUTOFF, categories=(_OPERAIO,), role="was_operaio")
    period = None if start is None else EmploymentPeriod(start)
    ctx = _context(7, period, clause)
    fact = SeniorityFact.since(date(2008, 12, 1), SenioritySource.EMPLOYER_RECORDS)
    ctx = replace(
        ctx,
        worker_category=category,
        request=replace(ctx.request, seniority=fact, roles=roles),
    )
    assert covers(ctx, clause) is expected


def test_window_can_accrue_for_a_hire_on_its_last_day() -> None:
    """June 30 is in the old window, even though one day earns no twelfth."""
    clause = _clause()
    ctx = _context(7, EmploymentPeriod(date(2026, 6, 30)), clause)
    (accrual,) = _yearly(ctx, clause)
    assert accrual.accrued == 0


def test_accrual_receives_days_from_the_run_opening_state_and_year_plan(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Three non-accruing days and three unresolved days are kept distinct."""
    days = tuple(date(2026, 6, n) for n in range(1, 7))
    clause = _clause()
    period = EmploymentPeriod(date(2026, 6, 1))
    plan = PlanAccrualDays(frozenset({days[2]}), frozenset({days[5]}))
    ctx = _context(7, period, clause, plan=plan)
    pattern = WorkPattern((Decimal(7),) * 5 + (Decimal(0),) * 2)
    request = replace(ctx.request, work_pattern=pattern)
    ctx = replace(ctx, request=request)
    ccnl = ctx.contract.ccnl
    closed = Mock(return_value=(frozenset({days[0]}), frozenset({days[3]})))
    suspended = Mock(return_value=frozenset({days[1]}))
    unknown = Mock(return_value=frozenset({days[4]}))
    rule = Mock()
    accrual = Mock()
    monkeypatch.setattr(services, "window_days", closed)
    monkeypatch.setattr(services, "run_non_accruing_days", suspended)
    monkeypatch.setattr(services, "unknown_accrual_days", unknown)
    monkeypatch.setattr(services, "worker_accrual_rule", rule)
    monkeypatch.setattr(ExtraMonthAccrual, "of", accrual)
    assert _accrual(ctx, clause, 2026) is accrual.return_value
    closed.assert_called_once_with(request.opening_state.accrual.extra_month_windows)
    suspended.assert_called_once_with(request, ccnl)
    unknown.assert_called_once_with(request.events, ccnl, request)
    rule.assert_called_once_with(ccnl, "C3", _IMPIEGATO)
    accrual.assert_called_once_with(
        schedule(clause),
        2026,
        period,
        non_accruing_days=frozenset(days[:3]),
        unknown_days=frozenset(days[3:]),
        rule=rule.return_value,
        pattern=pattern,
    )
