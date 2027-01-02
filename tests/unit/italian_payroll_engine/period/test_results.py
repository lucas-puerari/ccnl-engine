"""Unit tests for PeriodId, PeriodCalculationRequest and PeriodResult."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.cash.account.models import (
    EarningsYtd,
    TaxYtd,
)
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.capability.results import CapabilityReport
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.irpef.results import TaxComputation
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import (
    BaseSalaryEarning,
    CompetencePeriod,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.benefit.results import BenefitBreakdown
from tests.integration.italian_payroll_engine.withholding.builders import (
    calendar_schedule,
)

_ZERO = Decimal(0)
_PERIOD = PeriodId(year=2026, month=1)
_DATE = date(2026, 1, 31)
_CCNL = "metalmeccanico-federmeccanica"
_LEVEL = "C3"


def _make_result(**kwargs: object) -> PeriodResult:
    defaults: dict[str, object] = {
        "period_id": _PERIOD,
        "payment_date": _DATE,
        "period_gross": Decimal("2158.26"),
        "period_net": Decimal("1674.42"),
        "period_employer_cost": Decimal("2969.92"),
        "closing_state": PeriodState(cash=TaxCashState()),
        "pay_items": (),
        "ledger_entries": (),
        "capability_report": CapabilityReport.empty(2026),
        "contribution_breakdown": ContributionBreakdown(
            employee=_ZERO, employer=_ZERO, components=()
        ),
        "tax_computation": TaxComputation(
            ordinary_tax=_ZERO,
            trattamento_integrativo=_ZERO,
            withholding_due=_ZERO,
            components=(),
        ),
        "benefit_breakdown": BenefitBreakdown(
            value=_ZERO,
            cash=_ZERO,
            irpef_base=_ZERO,
            inps_base=_ZERO,
            employer_cost=_ZERO,
        ),
    }
    defaults.update(kwargs)
    return PeriodResult(**defaults)  # type: ignore[arg-type]


class TestPeriodId:
    """PeriodId validates year and month ranges and is immutable."""

    def test_stores_year_and_month(self) -> None:
        """Year and month are stored as provided."""
        pid = PeriodId(year=2026, month=3)
        assert pid.year == 2026
        assert pid.month == 3

    def test_month_zero_raises(self) -> None:
        """month=0 raises ValueError."""
        with pytest.raises(InvalidInputError, match="month"):
            PeriodId(year=2026, month=0)

    def test_month_thirteen_raises(self) -> None:
        """month=13 raises ValueError."""
        with pytest.raises(InvalidInputError, match="month"):
            PeriodId(year=2026, month=13)

    def test_year_zero_raises(self) -> None:
        """year=0 raises ValueError."""
        with pytest.raises(InvalidInputError, match="year"):
            PeriodId(year=0, month=1)


class TestPeriodCalculationRequest:
    """PeriodCalculationRequest stores period, CCNL reference, and YTD state."""

    def test_stored_fields(self) -> None:
        """All explicitly supplied fields are stored and retrievable."""
        state = PeriodState(
            cash=TaxCashState(
                tax=TaxYtd(irpef=Decimal("1000.00")),
            )
        )
        req = PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 28),
            ccnl_id=_CCNL,
            level_code=_LEVEL,
            opening_state=state,
        )
        assert req.period_id == PeriodId(year=2026, month=6)
        assert req.payment_date == date(2026, 6, 28)
        assert req.ccnl_id == _CCNL
        assert req.level_code == _LEVEL
        assert req.opening_state is state

    def test_default_opening_state_is_zero(self) -> None:
        """The employer is stored; opening_state defaults to PeriodState.zero()."""
        req = PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=_PERIOD,
            payment_date=_DATE,
            ccnl_id=_CCNL,
            level_code=_LEVEL,
        )
        assert req.employer == EmployerProfile(headcount=Headcount(50))
        assert req.opening_state == PeriodState.zero()

    def test_frozen(self) -> None:
        """PeriodCalculationRequest is immutable: assignment raises AttributeError."""
        req = PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=_PERIOD,
            payment_date=_DATE,
            ccnl_id=_CCNL,
            level_code=_LEVEL,
        )
        with pytest.raises(AttributeError):
            req.level_code = "B2"  # type: ignore[misc]

    def test_year_guard_raises_when_tax_year_mismatch(self) -> None:
        """An opening state of another tax year raises InvalidInputError."""
        prior_year_state = PeriodState(
            cash=TaxCashState(
                tax_year=2025,
            )
        )
        with pytest.raises(InvalidInputError, match="opening_state is for tax year"):
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(50)),
                period_id=PeriodId(year=2026, month=1),
                payment_date=date(2026, 1, 31),
                ccnl_id=_CCNL,
                level_code=_LEVEL,
                opening_state=prior_year_state,
            )

    def test_payment_before_period_start_raises(self) -> None:
        """A run cannot be paid before its competence period starts."""
        with pytest.raises(InvalidInputError, match="before the start"):
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(50)),
                period_id=PeriodId(year=2026, month=3),
                payment_date=date(2026, 2, 28),
                ccnl_id=_CCNL,
                level_code=_LEVEL,
            )

    def test_run_of_next_tax_year_rejects_current_year_state(self) -> None:
        """December paid on 13 January belongs to 2027, not to a 2026 state."""
        state_2026 = PeriodState(
            cash=TaxCashState(
                tax_year=2026,
            )
        )
        with pytest.raises(InvalidInputError, match="belongs to tax year 2027") as info:
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(50)),
                period_id=PeriodId(year=2026, month=12),
                payment_date=date(2027, 1, 13),
                ccnl_id=_CCNL,
                level_code=_LEVEL,
                opening_state=state_2026,
            )
        assert info.value.feature == "tax_year"

    def test_run_paid_by_twelve_january_accepts_current_year_state(self) -> None:
        """December paid on 12 January stays in the 2026 state."""
        state_2026 = PeriodState(
            cash=TaxCashState(
                tax_year=2026,
            )
        )
        req = PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=12),
            payment_date=date(2027, 1, 12),
            ccnl_id=_CCNL,
            level_code=_LEVEL,
            opening_state=state_2026,
        )
        assert req.opening_state.tax_year == 2026

    def test_withholding_schedule_of_other_tax_year_raises(self) -> None:
        """The withholding schedule must belong to the attributed tax year."""
        with pytest.raises(InvalidInputError, match=r"withholding_schedule\.year"):
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(50)),
                period_id=PeriodId(year=2026, month=12),
                payment_date=date(2027, 1, 13),
                ccnl_id=_CCNL,
                level_code=_LEVEL,
                withholding_schedule=calendar_schedule(WorkCalendar(year=2026)),
            )

    def test_year_guard_passes_when_tax_year_none(self) -> None:
        """Manually constructed state with tax_year=None bypasses the year guard."""
        req = PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=_PERIOD,
            payment_date=_DATE,
            ccnl_id=_CCNL,
            level_code=_LEVEL,
            opening_state=PeriodState.zero(),
        )
        assert req.opening_state.tax_year is None

    def test_year_guard_passes_when_tax_year_matches(self) -> None:
        """opening_state.tax_year == period_id.year is accepted."""
        current_state = PeriodState(
            cash=TaxCashState(
                tax_year=2026,
            )
        )
        req = PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 28),
            ccnl_id=_CCNL,
            level_code=_LEVEL,
            opening_state=current_state,
        )
        assert req.opening_state.tax_year == 2026


class TestPeriodCalculationResult:
    """PeriodResult stores all output fields and is immutable."""

    def test_stored_scalar_fields(self) -> None:
        """All scalar fields are stored and retrievable after construction."""
        result = _make_result()
        assert result.period_id == _PERIOD
        assert result.payment_date == _DATE
        assert result.period_gross == Decimal("2158.26")
        assert result.period_net == Decimal("1674.42")
        assert result.period_employer_cost == Decimal("2969.92")

    def test_stored_closing_state(self) -> None:
        """closing_state is stored by identity."""
        cs = PeriodState(
            cash=TaxCashState(
                earnings=EarningsYtd(gross=Decimal("2158.26")),
            )
        )
        result = _make_result(closing_state=cs)
        assert result.closing_state is cs

    def test_leave_balances_are_the_closing_balances_by_vintage(self) -> None:
        """Unused earlier leave is reported separately from this year's accrual."""
        carried = LeaveBalance(LeaveBucket.FERIE, 2025, Decimal(24), Decimal(12))
        current = LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(36), Decimal(0))
        state = PeriodState(
            accrual=EmploymentAccrualState(
                leave=LeaveAccount(balances=(carried, current)),
            )
        )
        balances = _make_result(closing_state=state).leave_balances
        assert balances == (carried, current)
        assert tuple(balance.residual for balance in balances) == (
            Decimal(1),
            Decimal(3),
        )

    def test_pay_items_and_ledger_stored(self) -> None:
        """pay_items and ledger_entries tuples are stored by identity."""
        cp = CompetencePeriod(year=2026, month=1)
        item = BaseSalaryEarning(
            item_id="base_salary_2026_01",
            competence_period=cp,
            payment_date=_DATE,
            quantity=Decimal(1),
            amount=Decimal("2158.26"),
        )
        entry = LedgerEntry(
            entry_id="cash_earnings_2026_01",
            competence_period=cp,
            payment_date=_DATE,
            pay_item_id="base_salary_2026_01",
            pay_item_kind="base_salary_earning",
            account=AccountKind.CASH_EARNINGS,
            amount=Decimal("2158.26"),
        )
        result = _make_result(pay_items=(item,), ledger_entries=(entry,))
        assert len(result.pay_items) == 1
        assert result.pay_items[0] is item
        assert len(result.ledger_entries) == 1
        assert result.ledger_entries[0] is entry

    def test_frozen(self) -> None:
        """PeriodResult is immutable: assignment raises AttributeError."""
        result = _make_result()
        with pytest.raises(AttributeError):
            result.period_net = Decimal(0)  # type: ignore[misc]
