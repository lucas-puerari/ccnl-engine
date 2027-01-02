"""Final substitute tax postings after allocating the worker contributions."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    MaternityLeaveEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmployerActivity,
    EmploymentPeriod,
    EmploymentSector,
    PriorYearTaxFacts,
    PublicEndOfService,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.renewal.services import run_renewal
from italian_payroll_engine.period.step.services import RunEvents, run_events
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext

_CENT = Decimal("0.01")


def _context(request: PeriodCalculationRequest) -> RunContext:
    return build_context(request, bundled_repository(), bundled_policies())


def _tourism(*events: WorkEvent, hourly: bool) -> RunContext:
    return _context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 7),
            payment_date=date(2026, 7, 28),
            ccnl_id="turismo-federalberghi",
            level_code="4",
            employer=EmployerProfile(
                headcount=Headcount(20), activity=EmployerActivity.OTHER
            ),
            sector=EmploymentSector.PRIVATE,
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            category=WorkerCategory.OPERAIO,
            ordinary_hours_worked=ContributableHours(Decimal(0)) if hourly else None,
            hourly_pay_elements=Decimal(0) if hourly else None,
            roles=frozenset({"extra"}) if hourly else frozenset(),
            prior_year=PriorYearTaxFacts(
                employment_income=None if hourly else Decimal(30000)
            ),
            events=events,
        )
    )


def test_a_night_supplement_is_reposted_when_ordinary_taxable_cannot_hold_inps() -> (
    None
):
    """L. 199/2025 art. 1 cc. 10-11: the 15% base leaves room for employee INPS."""
    absence = AbsenceEvent(
        date(2026, 7, 1), Decimal(184), end_date=date(2026, 7, 31), no_pay_due=True
    )
    ctx = _tourism(
        absence, NightShiftEvent(date(2026, 7, 15), Decimal(100)), hourly=False
    )
    original = run_events(ctx)
    final = run_renewal(ctx, original)
    gross = Decimal(100)
    # Worker IVS, CIGS and FIS on EUR 100, rounded per component.
    employee = sum(
        (gross * Decimal(rate)).quantize(_CENT, ROUND_HALF_UP)
        for rate in ("0.0919", "0.0030", "0.0026667")
    )
    eligible = gross - employee
    assert original.totals.work_time_cap_used == gross
    assert final.totals.work_time_cap_used == eligible
    assert final.totals.irpef_base - original.totals.irpef_base == employee
    assert [
        entry.amount
        for entry in final.entries
        if entry.account is AccountKind.SUBSTITUTE_TAX
    ] == [
        (eligible * Decimal("0.15")).quantize(_CENT, ROUND_HALF_UP),
    ]


def test_a_maternity_top_up_alone_exposes_missing_prior_income() -> None:
    """Even without paid hours, a top-up can carry the minimum renewal increment."""
    ctx = _tourism(
        MaternityLeaveEvent(date(2026, 6, 2), date(2026, 11, 2)), hourly=True
    )
    original = run_events(ctx)
    assert ctx.renewal is None
    final = run_renewal(ctx, original)
    assert final.totals.renewal is not None
    assert final.totals.renewal.reason_code == "prior_income_unknown"
    assert [
        (issue.fact, issue.blocks)
        for issue in final.totals.issues
        if issue.code == "rinnovo_eligibility_unknown"
    ] == [
        ("employment_income", True),
    ]
    assert not [
        entry for entry in final.entries if entry.account is AccountKind.SUBSTITUTE_TAX
    ]


@pytest.mark.parametrize(
    ("income", "eligible"), [("32999.99", True), ("33000", True), ("33000.01", False)]
)
def test_only_eligible_income_moves_the_minimo_increment_to_substitute_tax(
    income: str, *, eligible: bool
) -> None:
    """L. 199/2025 art. 1 c. 7 taxes the renewal at 5% up to EUR 33,000 inclusive."""
    ctx = _context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 6),
            payment_date=date(2026, 6, 26),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            sector=EmploymentSector.PRIVATE,
            prior_year=PriorYearTaxFacts(employment_income=Decimal(income)),
        )
    )
    original = RunEvents(*variable_events(ctx))
    final = run_renewal(ctx, original)
    # Signed 22 November 2025 renewal: June 2026 C3 less the June 2025 table.
    increment = Decimal("2211.43") - Decimal("2158.26") if eligible else Decimal(0)
    assert final.totals.renewal_taxed == increment
    assert final.totals.irpef_base == -increment
    assert final.totals.renewal is not None
    assert final.totals.renewal.reason_code == (
        "renewal_increment_in_minimum_taxed"
        if eligible
        else "prior_income_above_ceiling"
    )
    expected_tax = (
        [("1075", (increment * Decimal("0.05")).quantize(_CENT, ROUND_HALF_UP))]
        if eligible
        else []
    )
    assert [
        (entry.remittance_code, entry.amount)
        for entry in final.entries
        if entry.account is AccountKind.SUBSTITUTE_TAX
    ] == expected_tax
    assert final.items == original.items


def test_a_bonus_before_the_renewal_table_is_left_ordinary() -> None:
    """The Federmeccanica November 2025 renewal's first tranche is June 2026."""
    ctx = _context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 1),
            payment_date=date(2026, 1, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            sector=EmploymentSector.PRIVATE,
            prior_year=PriorYearTaxFacts(employment_income=Decimal(20000)),
            events=(BonusEvent(date(2026, 1, 12), Decimal(120)),),
        )
    )
    initial = RunEvents(*variable_events(ctx))
    final = run_renewal(ctx, initial)
    assert final.totals.renewal is None
    assert final.totals.renewal_taxed == 0
    assert final.totals.irpef_base == 120
    assert final.items == initial.items
    assert final.entries == initial.entries


def test_nurse_overtime_is_reposted_net_of_worker_contributions() -> None:
    """L. 207/2024 art. 1 c. 354: 5% of eligible overtime after employee INPS."""
    ctx = _context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="sanita-aran",
            level_code="PROFESSIONISTI",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            roles=frozenset({"infermiere"}),
            public_end_of_service=PublicEndOfService.TFR_INPS,
            events=(
                OvertimeEvent(
                    date(2026, 3, 10),
                    Decimal(8),
                    hourly_rate=Decimal(20),
                    multiplier=Decimal("1.25"),
                ),
            ),
        )
    )
    original = RunEvents(*variable_events(ctx))
    final = run_renewal(ctx, original)
    gross = Decimal(8) * 20 * Decimal("1.25")
    # CPDEL 8.85% and Fondo Credito 0.35%, each rounded separately. The
    # annual additional IVS threshold is not reached on this opening state.
    base = (ctx.monthly_gross + gross).quantize(Decimal(1), ROUND_HALF_UP)
    worker = sum(
        (base * Decimal(rate)).quantize(_CENT, ROUND_HALF_UP)
        for rate in ("0.0885", "0.0035")
    )
    net = gross - (gross * worker / base).quantize(_CENT, ROUND_HALF_UP)
    assert final.totals.nurse_overtime_gross == gross
    assert final.totals.nurse_overtime_taxed == net
    assert [
        (entry.remittance_code, entry.amount)
        for entry in final.entries
        if entry.account is AccountKind.SUBSTITUTE_TAX
    ] == [
        ("1069", (net * Decimal("0.05")).quantize(_CENT, ROUND_HALF_UP)),
    ]
