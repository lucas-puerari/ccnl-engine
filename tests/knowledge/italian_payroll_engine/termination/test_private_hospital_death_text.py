"""AIOP-ARIS Art. 75 pp. 99-100: money measured by the pay to month-end."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, TerminationTFREvent
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.run.models import PayrollRun, RunKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def test_death_balance_is_separate_from_wages_and_tfr() -> None:
    """Accrued pay is 753.22 + 51.65 = 804.87 after component rounding.

    The award completes the ordinary 1609.73, so is 804.86, with tax of
    160.97 at the 20% TFR rate. Accrued pay remains ordinary pay.
    """
    hired, ends = date(2020, 1, 1), date(2026, 3, 16)
    tfr = TerminationTFREvent(
        ends, amount=Decimal(1000), separate_tax_rate=Decimal("0.20")
    )
    death, resignation = (
        commercio_run(
            tfr,
            ccnl_id="sanita-privata-aiop-aris",
            level_code="A1",
            roles=frozenset({"radiation_risk"}),
            employment_period=EmploymentPeriod(hired, ends, ended_by=cause),
        )
        for cause in (TerminationCause.DEATH, TerminationCause.RESIGNATION)
    )
    (balance,) = (i for i in death.pay_items if i.kind == "death_month_balance_item")
    (decision,) = (
        d for d in death.decisions if d.reason_code == "death_month_balance_due"
    )
    assert decision.inputs["accrued_wage"] == Decimal("804.87")
    assert balance.amount == Decimal("804.86")
    assert death.period_gross - resignation.period_gross == Decimal("804.86")
    assert [
        entry.amount
        for entry in death.ledger_entries
        if entry.pay_item_kind == balance.kind
        and entry.account is AccountKind.SEPARATE_TAX
    ] == [Decimal("160.97")]
    assert death.contribution_breakdown == resignation.contribution_breakdown
    assert death.extra_months == resignation.extra_months
    assert death.closing_state.termination.death_month_balance_paid_by is not None
    assert death.progressives.tfr_accrued == resignation.progressives.tfr_accrued


def test_balance_is_due_after_the_payslip_of_the_month() -> None:
    """March was paid to the day 16, 804.87; the heirs still get 804.86."""
    hired, ends = date(2020, 1, 1), date(2026, 3, 16)
    march = commercio_run(
        ccnl_id="sanita-privata-aiop-aris",
        level_code="A1",
        roles=frozenset({"radiation_risk"}),
        employment_period=EmploymentPeriod(hired, ends),
    )
    death = commercio_run(
        TerminationTFREvent(
            ends, amount=Decimal(1000), separate_tax_rate=Decimal("0.20")
        ),
        ccnl_id="sanita-privata-aiop-aris",
        level_code="A1",
        roles=frozenset({"radiation_risk"}),
        run=PayrollRun(run_kind=RunKind.TERMINATION, month=3, year=2026),
        opening=march.closing_state,
        employment_period=EmploymentPeriod(hired, ends, TerminationCause.DEATH),
    )
    assert [
        i.amount for i in death.pay_items if i.kind == "death_month_balance_item"
    ] == [Decimal("804.86")]


def test_balance_preserves_same_month_hire_and_unpaid_absence() -> None:
    """19/26 of 1467.45 is 1072.37; 6/26 is 338.64; one day costs 56.44."""
    hired, ends = date(2026, 3, 10), date(2026, 3, 16)
    unpaid = AbsenceEvent(date(2026, 3, 11), Decimal(6), working_days=1)
    death, continued = (
        commercio_run(
            unpaid,
            ccnl_id="sanita-privata-aiop-aris",
            level_code="A",
            employment_period=period,
        )
        for period in (
            EmploymentPeriod(hired, ends, TerminationCause.DEATH),
            EmploymentPeriod(hired),
        )
    )
    (balance,) = (i for i in death.pay_items if i.kind == "death_month_balance_item")
    assert continued.paid_gross == death.paid_gross == Decimal("1015.93")
    assert death.paid_gross - balance.amount == Decimal("282.20")
    assert balance.amount == Decimal("733.73")
