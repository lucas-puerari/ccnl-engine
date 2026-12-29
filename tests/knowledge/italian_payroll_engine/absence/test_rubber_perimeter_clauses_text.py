"""Payroll consequences of signed base Art. 39 pp. 65-66 and Art. 40 p. 68."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent, MaternityLeaveEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
AGREEMENT = "gomma-plastica-federazione-gomma-plastica"

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def test_four_month_sickness_gap_restores_full_pay() -> None:
    """Art. 39 c. 10: a new illness after four clean months starts anew."""
    work = load_ccnl(AGREEMENT).work_rules
    assert work is not None
    sick = work.sickness_rules_by_category[WorkerCategory.IMPIEGATO]
    assert sick.cumulation is not None
    previous = SicknessEpisode("first", date(2026, 1, 1), date(2026, 4, 1))
    returning = SicknessEpisode("return", date(2026, 8, 2), date(2026, 8, 2))
    treatment = CumulativeTreatment(sick, sick.cumulation, returning, (previous,))
    assert treatment.chain_days(returning.started_on) == 1
    assert (Decimal("2162.08") / 26).quantize(Decimal("0.01")) == Decimal("83.16")


def test_dismissal_notice_keeps_sickness_pay_until_exit() -> None:
    """Art. 39 c. 12: employer supplies notice expiry as employment end.

    The 20 weekdays of illness out of the 22 of January mature no ROL (art. 9
    c. 4): 52 / 12 x 20 / 22 x 1644.73 / 173 = 37.45 less than 3417.03.
    """
    episode = SicknessEpisode(
        "notice", date(2026, 1, 5), date(2026, 1, 31), inps_recognized=True
    )
    result = run(
        "regular",
        1,
        ccnl=AGREEMENT,
        employment={
            "level_code": "I",
            "category": WorkerCategory.OPERAIO,
            "employment_period": EmploymentPeriod(date(2025, 1, 1), date(2026, 1, 31)),
        },
        events=(episode,),
    )
    assert result.period_gross == Decimal("3379.58")


def test_illness_after_maternity_is_paid_under_the_better_rule() -> None:
    """Art. 40 c. 5: caller states the illness start, not overlapping leave."""
    work = load_ccnl(AGREEMENT).work_rules
    assert work is not None
    assert work.insured_absence is not None
    maternity = work.insured_absence.maternity
    assert maternity is not None
    assert maternity.integration_end(date(2026, 1, 1)) == date(2026, 5, 31)
    sick = work.sickness_rules_by_category[WorkerCategory.IMPIEGATO]
    assert sick.cumulation is not None
    assert sick.cumulation.band_of(0).full_pay_days == 91
    maternity_run = run(
        "regular",
        6,
        ccnl=AGREEMENT,
        employment={"level_code": "I", "category": WorkerCategory.OPERAIO},
        events=(MaternityLeaveEvent(date(2026, 1, 1), date(2026, 6, 30)),),
    )
    sickness_run = run(
        "regular",
        6,
        ccnl=AGREEMENT,
        employment={"level_code": "I", "category": WorkerCategory.OPERAIO},
        events=(
            SicknessEpisode(
                "june", date(2026, 6, 1), date(2026, 6, 30), inps_recognized=True
            ),
        ),
    )
    assert maternity_run.period_gross == Decimal("3070.16")
    assert sickness_run.period_gross == Decimal("3204.34")


def _accrued(result: PeriodResult, bucket: LeaveBucket) -> Decimal:
    """Select the earned balance from a period calculation.

    Returns:
        The earned days or hours of the specified leave bucket.
    """
    return next(
        balance.accrued for balance in result.leave_balances if balance.bucket == bucket
    )


def test_sickness_and_maternity_preserve_contractual_leave() -> None:
    """Art. 39 c. 15 and art. 40 c. 4: ferie whole, ROL whole in maternity alone.

    Five weekdays of illness out of 22 mature no ROL (art. 9 c. 4).
    """
    ordinary = run(
        "regular",
        1,
        ccnl=AGREEMENT,
        employment={"level_code": "I", "category": WorkerCategory.OPERAIO},
    )
    sick = run(
        "regular",
        1,
        ccnl=AGREEMENT,
        employment={"level_code": "I", "category": WorkerCategory.OPERAIO},
        events=(
            SicknessEpisode(
                "ill", date(2026, 1, 5), date(2026, 1, 9), inps_recognized=True
            ),
        ),
    )
    maternity = run(
        "regular",
        1,
        ccnl=AGREEMENT,
        employment={"level_code": "I", "category": WorkerCategory.OPERAIO},
        events=(MaternityLeaveEvent(date(2026, 1, 1), date(2026, 1, 31)),),
    )
    for bucket in (LeaveBucket.FERIE, LeaveBucket.ROL):
        expected = _accrued(ordinary, bucket)
        assert expected > 0
        share = Decimal(17) / 22 if bucket is LeaveBucket.ROL else Decimal(1)
        assert round(_accrued(sick, bucket), 4) == round(expected * share, 4)
        assert _accrued(maternity, bucket) == expected


def test_requested_unpaid_leave_suspends_pay_and_accrual() -> None:
    """Art. 39 c. 16: employer records a qualifying unpaid leave."""
    ordinary = run(
        "regular",
        1,
        ccnl=AGREEMENT,
        employment={"level_code": "I", "category": WorkerCategory.OPERAIO},
    )
    leave = AbsenceEvent(
        date(2026, 1, 1),
        Decimal(173),
        end_date=date(2026, 1, 31),
        suspends_accrual=True,
        no_pay_due=True,
    )
    unpaid = run(
        "regular",
        1,
        ccnl=AGREEMENT,
        employment={"level_code": "I", "category": WorkerCategory.OPERAIO},
        events=(leave,),
    )
    assert unpaid.unpaid_absence_deduction == Decimal("1644.73")
    assert ordinary.unpaid_absence_deduction == 0
    assert all(balance.accrued == 0 for balance in unpaid.leave_balances)
