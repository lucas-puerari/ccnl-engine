"""2014 art. 62 PDF p. 64 and stone art. 69 bis PDF p. 65.

A full month on unpaid rehabilitation leave earns no contractual accrual or TFR:
wood D and stone 5 earn zero of their 160/12 = 13.3333 monthly ferie
hours (1.6667 days at eight hours), rather than one twelfth.
The caller states the certified leave and its dates; ordinary service earns
one-twelfth. Art. 69 bis also excludes TFR on the stone leave. Art. 60 p. 63
preserves only the job during educational leave, not pay or service seniority.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize(("sector", "level"), [("legno", "D"), ("lapidei", "5")])
def test_rehabilitation_leave_does_not_accrue_ferie(sector: str, level: str) -> None:
    """Art. 62 p. 64: permanent worker's public-service-certified treatment.

    The caller states a March 2026 treatment period, within the three-year
    job-retention ceiling, and suspends the contractual accrual. An ordinary
    month without a certified leave earns one twelfth instead.
    """
    absence = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(176),
        end_date=date(2026, 3, 31),
        working_days=22,
        no_pay_due=True,
        suspends_accrual=True,
    )
    result = commercio_run(
        absence,
        month=3,
        employer=EmployerProfile(headcount=Headcount(20), subsector=sector),
        ccnl_id=_ID,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
    )
    (ferie,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE]
    assert Decimal(ferie.accrued) == 0
    # Art. 62 p. 64: no direct, indirect or deferred employer cost.
    # Wood D: 1,639.71 + round(14.296) = 1,654.01; stone 5:
    # 1,718.71 + 12.75 = 1,731.46 (2024 pay tables and art. 45/45 bis).
    assert result.unpaid_absence_deduction == Decimal(
        "1654.01" if sector == "legno" else "1731.46"
    )
    # Art. 69 bis p. 65: the same exclusion for stone.
    assert (
        sum(
            (e.amount for e in result.ledger_entries if e.account == "tfr_accrual"),
            Decimal(0),
        )
        == 0
    )
    ordinary = commercio_run(
        month=3,
        employer=EmployerProfile(headcount=Headcount(20), subsector=sector),
        ccnl_id=_ID,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
    )
    (earned,) = [b for b in ordinary.leave_balances if b.bucket is LeaveBucket.FERIE]
    assert Decimal(earned.accrued).quantize(Decimal("0.0001")) == Decimal("1.6667")


@pytest.mark.parametrize(("sector", "level"), [("legno", "D"), ("lapidei", "5")])
def test_educational_leave_excludes_wages_ferie_and_tfr(
    sector: str, level: str
) -> None:
    """Art. 60 p. 63: a whole unpaid month preserves only the job.

    At wood D EUR 1,639.71 or stone 5 EUR 1,718.71 in March 2026,
    the stated unpaid absence excludes contractual TFR accrual and ferie
    rather than earning 160/12/8 = 1.6667 days. The employer offsets
    EUR 1,654.01 or EUR 1,731.46 in contractual salary and seniority.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(176),
            end_date=date(2026, 3, 31),
            working_days=22,
            no_pay_due=True,
            suspends_accrual=True,
        ),
        month=3,
        employer=EmployerProfile(headcount=Headcount(20), subsector=sector),
        ccnl_id=_ID,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
    )
    (ferie,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE]
    assert Decimal(ferie.accrued) == 0
    assert result.unpaid_absence_deduction == Decimal(
        "1654.01" if sector == "legno" else "1731.46"
    )
    assert (
        sum(
            (e.amount for e in result.ledger_entries if e.account == "tfr_accrual"),
            Decimal(0),
        )
        == 0
    )


@pytest.mark.parametrize(("sector", "level"), [("legno", "D"), ("lapidei", "5")])
def test_family_rehabilitation_leave_has_no_deferred_cost(
    sector: str, level: str
) -> None:
    """Art. 62 p. 64 and stone art. 68 p. 65 cover family care.

    At wood D EUR 1,639.71 or stone 5 EUR 1,718.71 in March 2026,
    the 22-day full absence has zero employer TFR cost and zero ferie days
    instead of 160/12/8 = 1.6667, exactly as for own rehabilitation.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(176),
            end_date=date(2026, 3, 31),
            working_days=22,
            no_pay_due=True,
            suspends_accrual=True,
        ),
        month=3,
        employer=EmployerProfile(headcount=Headcount(20), subsector=sector),
        ccnl_id=_ID,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
    )
    (ferie,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE]
    assert Decimal(ferie.accrued) == 0
    assert (
        sum(
            (e.amount for e in result.ledger_entries if e.account == "tfr_accrual"),
            Decimal(0),
        )
        == 0
    )


def test_stone_personal_family_leave_excludes_ferie_and_tfr() -> None:
    """Art. 67 and 69 bis p. 65: no wage or TFR on a full unpaid month.

    Stone level 5 is EUR 1,718.71 in March 2026; without the written,
    documented, approved leave it earns 160/12/8 = 1.6667 ferie days.
    The employer pays no wages for the 22 working days away and has no
    TFR cost on those wages.
    """
    employer = EmployerProfile(headcount=Headcount(20), subsector="lapidei")
    period = EmploymentPeriod(date(2024, 1, 1))
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(176),
        end_date=date(2026, 3, 31),
        working_days=22,
        no_pay_due=True,
        suspends_accrual=True,
    )
    # The caller has a written request documenting grave personal or family
    # need and employer approval under art. 67 p. 65. No such request is
    # inferred from an ordinary month without the stated leave event.
    result = commercio_run(
        leave,
        month=3,
        employer=employer,
        ccnl_id=_ID,
        level_code="5",
        category=WorkerCategory.OPERAIO,
        employment_period=period,
    )
    ordinary = commercio_run(
        month=3,
        employer=employer,
        ccnl_id=_ID,
        level_code="5",
        category=WorkerCategory.OPERAIO,
        employment_period=period,
    )
    (earned,) = [b for b in ordinary.leave_balances if b.bucket is LeaveBucket.FERIE]
    assert Decimal(earned.accrued).quantize(Decimal("0.0001")) == Decimal("1.6667")
    (ferie,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE]
    assert Decimal(ferie.accrued) == 0
    assert (
        sum(
            (e.amount for e in result.ledger_entries if e.account == "tfr_accrual"),
            Decimal(0),
        )
        == 0
    )
