"""Pay ABI overtime separately on the regular payroll's next-month pay date."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.api import PayrollEngine
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.models import OvertimeEarning
from italian_payroll_engine.period.inputs import PeriodFacts, PeriodInput
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.year.tax_year.closing.rules import close_tax_year
from tests.unit.italian_payroll_engine.builders import EMPLOYER_50, year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("bancari-abi")


def _overtime(day: date) -> PeriodFacts:
    return PeriodFacts(
        events=(
            OvertimeEvent(day, Decimal(2), annual_overtime_hours_before=Decimal(100)),
        )
    )


def _input(run: PayrollRun, payment: date, level: str = "3A1") -> PeriodInput:
    return PeriodInput(
        run=run,
        payment_date=payment,
        employment=year_plan(run.year, "bancari-abi", level).employment,
        employer=EMPLOYER_50,
    )


def _earning(result: PeriodResult) -> OvertimeEarning:
    (earning,) = (i for i in result.pay_items if isinstance(i, OvertimeEarning))
    return earning


def test_january_overtime_uses_january_pay_after_february_promotion() -> None:
    """2 x EUR 2,715.28 / 204.92 x 1.25 = EUR 33.13, not EUR 34.91."""
    engine = PayrollEngine()
    january = _input(PayrollRun.regular(2026, 1), date(2026, 1, 28))
    february = _input(PayrollRun.regular(2026, 2), date(2026, 2, 27), "3A2")
    facts = _overtime(date(2026, 1, 28))
    assert _earning(engine.calculate_period(replace(january, facts=facts))).amount == (
        Decimal("33.13")
    )
    ordinary = engine.calculate_period(january)
    assert ordinary.period_gross == Decimal("2715.28")
    assert not any(isinstance(item, OvertimeEarning) for item in ordinary.pay_items)
    february = replace(february, opening_state=ordinary.closing_state)
    with pytest.raises(InvalidInputError, match="outside period"):
        engine.calculate_period(replace(february, facts=facts))
    due = engine.calculate_period(
        replace(
            january,
            run=PayrollRun.adjustment(2026, 1),
            payment_date=february.payment_date,
            opening_state=ordinary.closing_state,
            facts=facts,
        )
    )
    earning = _earning(due)
    assert due.period_gross == earning.amount == Decimal("33.13")
    assert earning.payment_date == february.payment_date
    assert (earning.competence_period.year, earning.competence_period.month) == (
        2026,
        1,
    )
    item_id = earning.item_id
    (cash,) = (
        e
        for e in due.ledger_entries
        if e.account is AccountKind.CASH_EARNINGS and e.source_item_id == item_id
    )
    assert cash.competence_period == earning.competence_period
    assert cash.payment_date == february.payment_date
    paid = engine.calculate_period(replace(february, opening_state=due.closing_state))
    assert paid.period_gross == Decimal("2861.88")
    assert not any(isinstance(i, OvertimeEarning) for i in paid.pay_items)


@pytest.mark.parametrize(("payment_day", "tax_year"), [(12, 2026), (13, 2027)])
def test_december_overtime_uses_december_competence_in_january(
    payment_day: int, tax_year: int
) -> None:
    """Use December headroom for IVS and the real pay date for ordinary IRPEF."""
    engine = PayrollEngine()
    january = date(2027, 1, payment_day)
    promoted = _input(PayrollRun.regular(2027, 1), january, "3A2")
    december = _input(PayrollRun.regular(2026, 12), date(2026, 12, 28))
    december = replace(
        december,
        employment=replace(
            december.employment,
            contribution_history=ContributionHistory(date(2001, 1, 1)),
        ),
    )
    opening = PeriodState.zero()
    december = replace(
        december,
        opening_state=replace(
            opening,
            accrual=opening.accrual.with_inps_base(
                InpsBaseYtd(2026, Decimal(119543), additional_ivs=Decimal("633.19"))
            ),
        ),
        planned_payments=(),
    )
    ordinary = engine.calculate_period(december)
    opening = ordinary.closing_state
    next_slots: tuple[PaymentId, ...] = ()
    if tax_year == 2027:
        opening = close_tax_year(opening)
        next_slots = (PaymentId.parse(f"2027-01-regular@{january.isoformat()}"),)
    result = engine.calculate_period(
        replace(
            december,
            run=PayrollRun.adjustment(2026, 12),
            payment_date=january,
            facts=_overtime(date(2026, 12, 28)),
            opening_state=opening,
            planned_payments=next_slots,
        )
    )
    earning = _earning(result)
    assert result.period_gross == earning.amount == Decimal("33.46")
    assert earning.payment_date == january
    assert (earning.competence_period.year, earning.competence_period.month) == (
        2026,
        12,
    )
    after = result.closing_state
    assert after.cash.tax_year == tax_year
    (ivs,) = (
        c for c in result.contribution_breakdown.components if c.name == "ivs_employee"
    )
    assert ivs.base == Decimal(10)
    assert ivs.amount == Decimal("0.92")
    assert after.accrual.inps_base(2027) == opening.accrual.inps_base(2027)
    assert after.accrual.tfr_quota(2027) == opening.accrual.tfr_quota(2027)
    # ABI professional-area overtime is excluded from TFR (art. 90).
    assert after.accrual.tfr_quota(2026) == opening.accrual.tfr_quota(2026)
    assert after.accrual.inps_base(2026).own == Decimal(122318)
    # IVS 0.92, additional IVS 0.10, employee solidarity fund 0.02.
    assert after.cash.earnings.taxable - opening.cash.earnings.taxable == Decimal(
        "32.42"
    )
    if tax_year == 2026:
        after = close_tax_year(after)
    paid = engine.calculate_period(replace(promoted, opening_state=after))
    assert paid.period_gross == Decimal("2890.41")
