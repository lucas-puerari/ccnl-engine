"""Criminal-case suspension indemnity in the signed 2024 agreement."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, BonusEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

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
        ("afam-aran", "OPERATORE", WorkerCategory.IMPIEGATO, 36, "1552.86"),
        ("universita-aran", "OPERATORE", WorkerCategory.IMPIEGATO, 36, "1858.31"),
        ("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO, 36, "1880.26"),
    ],
)
def test_suspended_month(
    agreement: str, level: str, category: WorkerCategory, week: int, table: str
) -> None:
    """2024 art. 27 c. 7 p. 40: half of the tabellare, step included.

    The printed 2026 base for each level is halved once, not the monthly
    accessories. The unknown RIA is reported, not invented. The AFAM
    operator of six years is in the 3 to 8 band: 18,634.35 / 12 = 1,552.86.
    School common pay of 757.30 x .80 x .025 = 15.15; employer
    contribution 757.30 x .80 x .096 = 58.16.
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
    assert gross_before_public_tfr(result, paid=True) == (Decimal(table) / 2).quantize(
        Decimal("0.01")
    )
    assert any(i.code == "criminal_suspension_ria_unstated" for i in result.issues)
    assert any(i.code == "criminal_suspension_family" for i in result.issues)
    assert any(i.code == "criminal_suspension_accrual_reading" for i in result.issues)
    if agreement == "istruzione-ricerca-aran":
        assert result.paid_gross == Decimal("757.30") - Decimal("15.15")
        assert result.progressives.tfr_accrued == 0
        parts = {p.name: p.amount for p in result.contribution_breakdown.components}
        assert parts["tfr_employer"] == Decimal("58.16")
        assert "tfr_only_employer" not in parts
        assert result.extra_months[0].months == Decimal(3)
        assert result.leave_balances[0].accrued_twelfths == Decimal(32)


def test_ata_highest_tabellare_is_halved_before_adding_ria() -> None:
    """Arts. 22, 27 (PDF pp. 32, 42); 2025-27 A2: 23,487.79 / 12 = 1,957.32.

    At 35 years, half of 1,957.32 plus EUR 60 RIA leaves EUR 1,038.66.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(160),
            end_date=date(2026, 3, 31),
            reason="criminal_case_suspension",
            ria_monthly=Decimal(60),
        ),
        ccnl_id="istruzione-ricerca-aran",
        level_code="COLLABORATORE_SCOLASTICO",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(1990, 3, 1)),
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert gross_before_public_tfr(result, paid=True) == Decimal("1038.66")


@pytest.mark.parametrize(
    ("agreement", "level", "expected"),
    [
        pytest.param(
            "enti-ricerca-aran",
            "III",
            "2476.16",
            marks=pytest.mark.census("enti-ricerca-aran"),
        ),
        pytest.param(
            "universita-tecnologi-aran",
            "TECNOLOGO",
            "2186.34",
            marks=pytest.mark.census("universita-tecnologi-aran"),
        ),
        pytest.param(
            "afam-aran", "OPERATORE", "1018.11", marks=pytest.mark.census("afam-aran")
        ),
        pytest.param(
            "afam-aran",
            "DOCENTE_PRIMA_FASCIA",
            "1844.69",
            marks=pytest.mark.census("afam-aran"),
        ),
    ],
)
def test_scale_step_is_halved_and_only_ria_is_whole(
    agreement: str, level: str, expected: str
) -> None:
    """Art. 27 c. 7 PDF p. 42: the step is in the tabellare, RIA is apart.

    Art. 22 c. 1 PDF p. 32 names research and university staff and AFAM
    technical staff, art. 152 PDF p. 183 AFAM teachers. Hired 1 January 1996:
    thirty years of service. 2025-27 tables, yearly, 1 January 2026:
    C4 PDF p. 28, level III from 30: 57,987.83 / 12 / 2 = 2,416.16.
    B2 PDF p. 22, technologist 24 to 30: 51,032.20 / 12 / 2 = 2,126.34.
    D2 PDF pp. 32-33, 28 to 34: operator 22,994.65 / 12 / 2 = 958.11;
    teacher 42,832.38 / 12 / 2 = 1,784.69. EUR 60 of RIA is added whole.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(160),
            end_date=date(2026, 3, 31),
            reason="criminal_case_suspension",
            ria_monthly=Decimal(60),
        ),
        ccnl_id=agreement,
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(1996, 1, 1)),
    )
    assert gross_before_public_tfr(result, paid=True) == Decimal(expected)


def test_partial_month_and_stated_individual_seniority() -> None:
    """2024 art. 27 c. 7 p. 40: ten March days pay half the table.

    School 2026 table EUR 1,514.59 plus EUR 88.80 monthly allowance.
    Half table is EUR 757.30. With EUR 60 monthly RIA due, ten thirtieths
    of EUR 1,603.39 - EUR 817.30 = EUR 262.03 withheld; EUR 1,341.36 remains.
    CIA remaining is 88.80 x 20/30 = 59.20. Common pay of 1,282.16
    x .80 x .025 gives 25.64, leaving 1,315.72.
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
    assert result.paid_gross == Decimal("1315.72")
    assert not any(i.code == "criminal_suspension_ria_unstated" for i in result.issues)


def test_family_allowance_remains_payable_when_caller_states_it() -> None:
    """2024 art. 27 c. 7 p. 40: EUR 40 family allowance on EUR 757.30.

    Family allowance is neither salary nor an IRPEF, INPS or TFR base.
    Its entitlement and amount are declared by the employer.
    Gross is 757.30 + 40.00 - 15.15 = 782.15. Taxable falls by that same
    15.15, from 688.01 to 672.86. TFR is administered by INPS.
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
    assert result.paid_gross == Decimal("782.15")
    assert result.progressives.inps_base == Decimal("757.30")
    assert result.progressives.taxable == Decimal("672.86")
    assert result.progressives.tfr_accrued == 0
    assert any(
        item.kind == "family_allowance_earning" and item.amount == Decimal(40)
        for item in result.pay_items
    )


def test_february_whole_month_has_a_whole_indemnity() -> None:
    """2024 art. 27 c. 7 p. 40: whole February pays EUR 757.30.

    Twenty-eight calendar days fill the month, not 28/30 of its pay.
    757.30 x .80 x .025 = 15.15; paid gross is 742.15.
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
    assert result.paid_gross == Decimal("742.15")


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
