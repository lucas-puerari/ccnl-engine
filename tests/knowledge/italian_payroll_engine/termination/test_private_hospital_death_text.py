"""AIOP-ARIS Art. 75 pp. 99-100: money measured by the pay to month-end."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def test_death_balance_is_separate_from_wages_and_tfr() -> None:
    """March 17-31 has 13 pay days. (1506.44 + 103.29) x 13/26 = 804.87.

    At the TFR rate of 20%, tax on the entire noncontributory award is 160.97.
    Pay through the death date also has 13 pay days, and remains ordinary pay.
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
    assert balance.amount == Decimal("804.87")
    assert death.period_gross - resignation.period_gross == Decimal("804.87")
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
