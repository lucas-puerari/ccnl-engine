"""School 2007 art. 80(6) p. 73; AFAM 2005 art. 67(6) p. 54."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.reduced_pay.rules import with_reduced_pay
from italian_payroll_engine.extra_month.reduced_pay.services import reduced_shares
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.extra_month.services import run_accrual
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def _rateo() -> ExtraMonthAccrual:
    return ExtraMonthAccrual.of(
        ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "thirteenth", 12),
        2026,
        EmploymentPeriod(date(2026, 6, 1), date(2026, 6, 30)),
    )


@pytest.mark.parametrize(("count", "expected"), [(30, "0.5"), (15, "0.75")])
def test_calendar_share(count: int, expected: str) -> None:
    """Arts. 80(6) p. 73 and 67(6) p. 54: EUR 100 monthly rateo.

    Thirty days at 50% pay EUR 50; fifteen days pay EUR 75.
    """
    accrual = _rateo()
    shares = {date(2026, 6, day): Decimal("0.5") for day in range(1, count + 1)}
    scaled = with_reduced_pay(accrual, shares)
    assert (scaled.fraction * Decimal(1200)).quantize(Decimal("0.01")) == Decimal(
        expected
    ) * Decimal(100)


def test_school_half_prior_rateo() -> None:
    """School art. 80(6) p. 73: 2026 base 1,688.33/24 = EUR 70.35."""
    full = run(
        "thirteenth",
        12,
        ccnl="istruzione-ricerca-aran",
        employment={"level_code": "ASSISTENTE"},
        facts={"thirteenth_reduced_ratei": Decimal(0)},
    )
    half = run(
        "thirteenth",
        12,
        ccnl="istruzione-ricerca-aran",
        employment={"level_code": "ASSISTENTE"},
        facts={"thirteenth_reduced_ratei": Decimal("0.5")},
    )
    assert full.period_gross > half.period_gross
    assert full.period_gross - half.period_gross == Decimal("70.35")


def test_criminal_event_shares() -> None:
    """Arts. 80(6) p. 73 and 67(6) p. 54: 15 days at 50% pay EUR 75."""
    event = AbsenceEvent(
        date(2026, 6, 1),
        hours=Decimal(120),
        end_date=date(2026, 6, 15),
        reason="criminal_case_suspension",
        suspends_accrual=False,
    )
    for agreement, level in (
        ("istruzione-ricerca-aran", "ASSISTENTE"),
        ("afam-aran", "OPERATORE"),
    ):
        shares = reduced_shares(load_ccnl(agreement), (event,), level)
        assert (with_reduced_pay(_rateo(), shares).fraction * Decimal(1200)).quantize(
            Decimal("0.01")
        ) == Decimal(75)


def test_sickness_bands_and_parental_days() -> None:
    """School 2007 arts. 17 p. 27 and 80(6) p. 73: 90%, 50%, 80%."""
    ccnl = load_ccnl("istruzione-ricerca-aran")
    illness = SicknessEpisode("one", date(2026, 1, 1), date(2026, 12, 31))
    shares = reduced_shares(ccnl, (illness,))
    assert date(2026, 9, 27) not in shares  # day 270, full pay
    assert shares[date(2026, 9, 28)] == Decimal("0.9")
    assert shares[date(2026, 12, 27)] == Decimal("0.5")
    leave = ParentalLeaveEvent(
        date(2026, 6, 1),
        date(2026, 6, 30),
        date(2026, 1, 1),
        ParentalLeaveTaken(0, 0, 0),
        protection_ended_on=date(2026, 2, 1),
        topped_up_days_before=30,
    )
    assert reduced_shares(ccnl, (leave,))[date(2026, 6, 1)] == Decimal("0.8")
    university = load_ccnl("universita-aran")
    # Art. 93(1)(g), PDF p. 65, retains reduced sickness ratei;
    # D.Lgs. 151/2001 art. 34(5) preserves parental ratei.
    assert reduced_shares(university, (illness, leave)) == shares
    assert reduced_shares(load_ccnl("enti-ricerca-aran"), (illness, leave)) == {}


def test_isolated_run_uses_only_its_own_events() -> None:
    """School art. 80(6) p. 73: half of a 2026 EUR 140.69 rateo is lost.

    At EUR 1,688.33 a month the December thirteenth loses EUR 70.35.
    """
    event = AbsenceEvent(
        date(2026, 6, 1),
        hours=Decimal(160),
        end_date=date(2026, 6, 30),
        reason="criminal_case_suspension",
        suspends_accrual=False,
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 27),
        ccnl_id="istruzione-ricerca-aran",
        level_code="ASSISTENTE",
        run=PayrollRun.thirteenth(2026, 12),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        events=(event,),
    )
    accrual = run_accrual(
        request, load_ccnl("istruzione-ricerca-aran"), date(2026, 12, 27)
    )
    assert accrual is not None
    assert (accrual.fraction * Decimal("1688.33")).quantize(Decimal("0.01")) == Decimal(
        "1617.98"
    )
