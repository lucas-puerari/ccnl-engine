"""A death settlement cannot pay negative TFR after prior advances."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PeriodState,
    TerminationCause,
)
from italian_payroll_engine.severance.provision.models import (
    TfrAdvancePaid,
    TfrQuotaYtd,
)
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month


def test_death_with_advances_above_tfr_is_not_computed() -> None:
    """The settlement reports no payout when advances exceed accrual."""
    # A new hire has no opening fund; EUR 10,000 already advanced exceeds
    # the month's TFR quota, even without any revaluation.
    zero = PeriodState.zero()
    paid = TfrAdvancePaid(date(2026, 1, 10), Decimal(10000))
    opening = replace(
        zero,
        accrual=replace(
            zero.accrual, tfr_quotas=(TfrQuotaYtd(2026, Decimal(0), (paid,)),)
        ),
    )
    ended = date(2026, 1, 31)
    result = domestic_month(
        "lavoro-domestico-convivente",
        "BS",
        1,
        TerminationTFREvent(ended),
        period=EmploymentPeriod(date(2026, 1, 1), ended, TerminationCause.DEATH),
        opening=opening,
    )
    payouts = [d for d in result.decisions if d.capability == "termination_tfr"]
    assert len(payouts) == 2
    assert all(
        d.reason_code == "advances_above_tfr" and d.amount is None for d in payouts
    )
    assert any(
        issue.code == "tfr_settlement_advances_above_tfr" for issue in result.issues
    )
