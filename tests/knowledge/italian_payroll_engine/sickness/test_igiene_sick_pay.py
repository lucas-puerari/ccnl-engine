"""Igiene ambientale: the whole net pay for the sick days of the comporto.

Art. 43 C c. 1: "l'intera retribuzione globale mensile netta mediante
integrazione delle indennità a carico degli istituti assicuratori".  Level
C1 in 2026: 2148.77 + 10.33 EDR + 50.00 indennità integrativa = 2209.10.
An impiegato of the industria has no INPS sickness cover: the employer pays
the 5 sick days of March, 424.84, the days the month deducts.  Past the 180
days of INPS a month of sickness is paid whole, 2209.10.  Previambiente
(art. 65 c. 8) keeps the share of a part-time month at one.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PensionFundEnrolment,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = [
    pytest.mark.legal_scenario,
    pytest.mark.census("igiene-ambientale-utilitalia"),
]

_HIRED = date(2026, 1, 1)
_ONE = Decimal(1)
_EMPLOYER = EmployerProfile(headcount=Headcount(30), inps_sector=TaxSector.INDUSTRIA)


def _employment(
    hours: int | None = None, category: WorkerCategory = WorkerCategory.IMPIEGATO
) -> Employment:
    return Employment(
        ccnl_id="igiene-ambientale-utilitalia",
        level_code="C1",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(_HIRED, None),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=PensionFundEnrolment(
            "PREVIAMBIENTE",
            Decimal("0.013"),
            tfr_to_fund=True,
            conventional_base=Decimal(2000),
        ),
        category=category,
        weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=None if hours is None else WeeklyHours(Decimal(38)),
    )


def _sick_pay(month: int, episode: SicknessEpisode) -> Decimal:
    result = regular_period(
        employment=_employment(), month=month, events=(episode,), employer=_EMPLOYER
    )
    return sum(
        (
            d.amount or Decimal(0)
            for d in result.decisions
            if d.capability == "sickness"
        ),
        Decimal(0),
    )


def test_the_sick_days_are_paid_whole() -> None:
    """5 days in March: 424.84, what the month deducts for them."""
    episode = SicknessEpisode(
        "e", date(2026, 3, 10), date(2026, 3, 14), inps_recognized=True
    )
    assert _sick_pay(3, episode) == Decimal("424.84")


def test_past_the_inps_days_the_month_is_paid_whole() -> None:
    """August of an illness from January: the whole 2209.10."""
    episode = SicknessEpisode(
        "e", date(2026, 1, 5), date(2026, 9, 30), inps_recognized=True
    )
    assert _sick_pay(8, episode) == Decimal("2209.10")


def test_a_part_time_month_pays_previambiente_whole() -> None:
    """20 hours of 38: the share of the month paid is one."""
    result = regular_period(employment=_employment(20), month=3, employer=_EMPLOYER)
    (decision,) = [
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    ]
    assert decision.inputs["paid_share"] == 1


def test_a_month_of_paid_sick_days_pays_previambiente_whole() -> None:
    """An operaio sick 5 days, paid by the employer and the INPS advance."""
    episode = SicknessEpisode(
        "e", date(2026, 3, 10), date(2026, 3, 14), inps_recognized=True
    )
    result = regular_period(
        employment=_employment(category=WorkerCategory.OPERAIO),
        month=3,
        events=(episode,),
        employer=_EMPLOYER,
    )
    (decision,) = [
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    ]
    assert decision.inputs["paid_share"] == 1


@pytest.mark.parametrize(
    ("kinds", "gap"),
    [
        ((SickDayKind.CARENZA, SickDayKind.INDEMNIFIED), "8.82"),
        ((SickDayKind.INDEMNIFIED, SickDayKind.BEYOND_COMPORTO), "0"),
        ((), "0"),
    ],
    ids=["paid", "past_the_comporto", "no_sick_day"],
)
def test_the_gap_of_the_paid_sick_days(
    kinds: tuple[SickDayKind, ...], gap: str
) -> None:
    """Deducted 424.84, paid 416.02: a gap of 8.82 when the CCNL pays every day."""
    day = date(2026, 3, 10)
    segments = tuple(
        SickDaySegment(day, day, n, kind, Decimal(0), _ONE)
        for n, kind in enumerate(kinds)
    )
    pay = EpisodePay(
        segments,
        tuple(_ONE for _ in kinds),
        absence=Decimal("424.84"),
        inps=Decimal("254.90"),
        integration=Decimal("161.12"),
    )
    assert pay.paid_gap == Decimal(gap)
