"""Criminal-case suspension indemnity in the signed 2024 agreement."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, BonusEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


@pytest.mark.parametrize(
    ("agreement", "level", "category", "week", "table"),
    [
        (
            "istruzione-ricerca-aran",
            "COLLABORATORE_SCOLASTICO",
            WorkerCategory.OPERAIO,
            36,
            "1514.59",
        ),
        ("afam-aran", "OPERATORE", WorkerCategory.IMPIEGATO, 36, "1523.83"),
        ("universita-aran", "OPERATORE", WorkerCategory.IMPIEGATO, 36, "1858.31"),
        ("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO, 36, "1880.26"),
    ],
)
def test_suspended_month(
    agreement: str, level: str, category: WorkerCategory, week: int, table: str
) -> None:
    """2024 art. 27 c. 7 p. 40: half of tabellare plus full individual seniority.

    The printed 2026 base for each level is halved once, not the monthly
    accessories. The unknown RIA is reported, not invented.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(160),
            end_date=date(2026, 3, 31),
            reason="criminal_case_suspension",
        ),
        ccnl_id=agreement,
        level_code=level,
        category=category,
        weekly_hours=WeeklyHours(Decimal(week)),
        full_time_weekly_hours=WeeklyHours(Decimal(week)),
    )
    seniority = Decimal("29.03") if agreement == "afam-aran" else Decimal(0)
    assert (
        result.paid_gross == (Decimal(table) / 2).quantize(Decimal("0.01")) + seniority
    )
    assert any(i.code == "criminal_suspension_ria_unstated" for i in result.issues)
    assert any(i.code == "criminal_suspension_family" for i in result.issues)
    assert any(i.code == "criminal_suspension_accrual_reading" for i in result.issues)
    if agreement == "istruzione-ricerca-aran":
        # Art. 2120 cc. 1, 3 c.c.: actual EUR 757.30 / 13.5 = EUR 56.10.
        assert result.progressives.tfr_accrued == Decimal("56.10")
        assert result.extra_months[0].months == Decimal(3)
        assert result.leave_balances[0].accrued_twelfths == Decimal(32)


def test_partial_month_and_stated_individual_seniority() -> None:
    """2024 art. 27 c. 7 p. 40: ten March days pay half the table.

    School 2026 table EUR 1,514.59 plus EUR 88.80 monthly allowance.
    Half table is EUR 757.30. With EUR 60 monthly RIA due, ten thirtieths
    of EUR 1,603.39 - EUR 817.30 = EUR 262.03 withheld; EUR 1,341.36 remains.
    """
    event = AbsenceEvent(
        date(2026, 3, 10),
        Decimal(80),
        end_date=date(2026, 3, 19),
        reason="criminal_case_suspension",
        ria_monthly=Decimal(60),
    )
    result = commercio_run(
        event,
        ccnl_id="istruzione-ricerca-aran",
        level_code="COLLABORATORE_SCOLASTICO",
        category=WorkerCategory.OPERAIO,
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert result.unpaid_absence_deduction == Decimal("262.03")
    assert result.paid_gross == Decimal("1341.36")
    assert not any(i.code == "criminal_suspension_ria_unstated" for i in result.issues)


def test_family_allowance_remains_payable_when_caller_states_it() -> None:
    """2024 art. 27 c. 7 p. 40: EUR 40 family allowance on EUR 757.30.

    Family allowance is neither salary nor an IRPEF, INPS or TFR base.
    Its entitlement and amount are declared by the employer.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(160),
            end_date=date(2026, 3, 31),
            reason="criminal_case_suspension",
        ),
        BonusEvent(date(2026, 3, 10), Decimal(40), kind="family_allowance"),
        ccnl_id="istruzione-ricerca-aran",
        level_code="COLLABORATORE_SCOLASTICO",
        category=WorkerCategory.OPERAIO,
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert result.paid_gross == Decimal("797.30")
    assert result.progressives.inps_base == Decimal("757.30")
    assert result.progressives.taxable == Decimal("688.01")
    assert result.progressives.tfr_accrued == Decimal("56.10")
    assert any(
        item.kind == "family_allowance_earning" and item.amount == Decimal(40)
        for item in result.pay_items
    )


def test_february_whole_month_has_a_whole_indemnity() -> None:
    """2024 art. 27 c. 7 p. 40: whole February pays EUR 757.30.

    Twenty-eight calendar days fill the month, not 28/30 of its pay.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 2, 1),
            Decimal(160),
            end_date=date(2026, 2, 28),
            reason="criminal_case_suspension",
            ria_monthly=Decimal(0),
        ),
        month=2,
        ccnl_id="istruzione-ricerca-aran",
        level_code="COLLABORATORE_SCOLASTICO",
        category=WorkerCategory.OPERAIO,
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert result.paid_gross == Decimal("757.30")


def test_settlement_is_caller_stated_arrears() -> None:
    """2024 art. 27 cc. 8-9 p. 40: employer's EUR 100 balance is arrears.

    The entitlement excludes presence-dependent extras and sanctions.
    """
    result = commercio_run(
        ArrearsEvent(
            date(2026, 3, 10), Decimal(100), reference_period=PeriodId(2026, 2)
        ),
        ccnl_id="istruzione-ricerca-aran",
        level_code="COLLABORATORE_SCOLASTICO",
        category=WorkerCategory.OPERAIO,
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "contract_renewal_arrears"
        ),
        Decimal(0),
    ) == Decimal(100)
