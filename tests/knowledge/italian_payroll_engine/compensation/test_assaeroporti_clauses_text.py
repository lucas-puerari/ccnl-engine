"""Airport operators, Parte Specifica 2025-2027 (PDF pages).

Level 4 in March 2026: minimo 1,307.47 and contingenza 522.19.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import (
    SeriousIllnessKind,
    SicknessEpisode,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PeriodState,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("trasporto-aereo-assaeroporti")

_CCNL = "trasporto-aereo-assaeroporti"
_HIRED = date(2025, 1, 1)
_PRIOR = date(2025, 1, 1)


def _march(
    *events: WorkEvent,
    level: str = "4",
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    roles: frozenset[str] = frozenset(),
    days: int = 22,
    opening: PeriodState | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=level,
                category=category,
                roles=roles,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(
                    _HIRED, SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=events,
                presence_days=days,
                site_presence_days=days,
                regione="IT-25",
                comune_belfiore="A005",
            ),
            opening_state=opening or PeriodState.zero(),
        )
    )


def _item(result: PeriodResult, code: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if code in i.item_id]


@pytest.mark.parametrize(
    ("roles", "code", "paid"),
    [
        (frozenset[str](), "G24_NONSHIFT_DAILY", "153.34"),
        (frozenset({"rotating_shift_h16_h24"}), "G24_SHIFT_DAILY", "126.06"),
        (frozenset({"rotating_shift_h16_h24"}), "G25_SHIFT_DAILY", "5.72"),
        (frozenset({"airport_within_20km"}), "G26_NEAR_DAILY", "4.62"),
        (frozenset({"airport_over_20km"}), "G26_FAR_DAILY", "5.72"),
    ],
    ids=["daily-day-work", "daily-shift", "shift", "field-near", "field-far"],
)
def test_twenty_two_days_of_presence(
    roles: frozenset[str], code: str, paid: str
) -> None:
    """Artt. G24-G26 (pp. 41-42), on 22 days of presence from July 2025.

    G24: 3.97 + 3.00 without rotating shifts, 2.73 + 3.00 with them; G25 0.26
    on rotating shifts; G26 0.21 up to 20 km from the city, 0.26 beyond.
    """
    result = _march(category=WorkerCategory.OPERAIO, roles=roles)

    assert _item(result, code) == [Decimal(paid)]


def test_ten_hours_of_travel() -> None:
    """Art. G31 c. 4 (p. 44): 10% of the hourly pay for each hour travelled.

    Level 3: (1,448.62 + 524.52) / 173 x 10% x 10 = 11.41.
    """
    result = _march(
        TravelAllowanceEvent(
            event_date=date(2026, 3, 10),
            days=1,
            outside_municipality=True,
            meals_lodging="both",
            travel_hours=Decimal(10),
        ),
        level="3",
    )

    assert _item(result, "_evt0") == [Decimal("11.41")]


def _sick_pay(
    prior_days: int,
    *,
    kind: SeriousIllnessKind | None = None,
    prior_in_hospital: bool = False,
) -> Decimal:
    zero = fresh_tax_year(2026)
    end = _PRIOR + timedelta(days=prior_days - 1)
    stays = ((_PRIOR, end),) if prior_in_hospital else ()
    earlier = (
        (SicknessEpisode("prior", _PRIOR, end, hospital_stays=stays),)
        if prior_days
        else ()
    )
    opening = replace(zero, accrual=replace(zero.accrual, sickness_episodes=earlier))
    result = _march(
        SicknessEpisode(
            "now",
            date(2026, 3, 9),
            date(2026, 3, 11),
            hospital_stays=(),
            serious_illness_kind=kind,
        ),
        opening=opening,
    )
    return sum(_item(result, "_evt0_crnz") + _item(result, "_evt0_intg"), Decimal(0))


@pytest.mark.parametrize(
    ("prior_days", "in_hospital", "paid"),
    [
        (0, False, "211.11"),
        (190, False, "105.56"),
        (370, False, "0"),
        (190, True, "211.11"),
    ],
    ids=["within-six-months", "second-six-months", "past-a-year", "hospital"],
)
def test_three_sick_days_after_the_earlier_ones(
    prior_days: int, in_hospital: bool, paid: str
) -> None:
    """Art. G34 c. 6 (p. 45): six months full, six at half, then nothing.

    An office worker, paid by the employer: 3 x (1,307.47 + 522.19) / 26 =
    211.11, half of it 105.56.  Days in hospital are not counted.
    """
    assert _sick_pay(prior_days, prior_in_hospital=in_hospital) == Decimal(paid)


@pytest.mark.parametrize(
    ("kind", "prior_days", "paid"),
    [
        (SeriousIllnessKind.ONCOLOGICAL, 190, "211.11"),
        (SeriousIllnessKind.ONCOLOGICAL, 370, "211.11"),
        (SeriousIllnessKind.ATTESTED_DISABILITY, 190, "211.11"),
        (SeriousIllnessKind.ATTESTED_DISABILITY, 370, "105.56"),
    ],
    ids=["oncological-190", "oncological-370", "disability-190", "disability-370"],
)
def test_the_longer_limits(
    kind: SeriousIllnessKind, prior_days: int, paid: str
) -> None:
    """Art. G34 c. 9-10 (p. 46): tripled for the illnesses, +30% for disability.

    Tripled, full pay lasts 549 days; with 30% more it lasts 238 and the post
    is kept 475.
    """
    assert _sick_pay(prior_days, kind=kind) == Decimal(paid)
