"""Aziende termali art. 44 point 4 I (PDF p. 53): the six months of the top-up.

"l'azienda integrerà l'indennità corrisposta dall'INPS fino al 100% della
retribuzione netta dal quarto giorno di malattia fino a sei mesi."

One unbroken sickness counts the months of the calendar: from 9 January 2026
they end on Wednesday 8 July, day 181.  July, level 5, hired in 2026: a day is
69.01 (8 hours of 1,495.28 / 173.33).  INPS pays 180 days of the year, to 7
July, so the employer pays the whole of 8 July.

Full net from the fourth day, Monday 9 to Wednesday 18 March 2026, level 3,
1,681.94 a month: the INPS share bears no contribution, so the pay left after
the worker's is the one of the month worked.  INPS rounds each base to the
euro, so the two months agree within ten cents.  Level 3 is above the minimum
contribution base, level 5 is not.
"""

from __future__ import annotations

from datetime import date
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
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("aziende-termali-federterme")

_HIRED = date(2026, 1, 1)
_DAY = Decimal("69.01")
_CATEGORIES = pytest.mark.parametrize(
    "category",
    [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO],
    ids=["operaio", "impiegato"],
)


def _july(ended_on: date, category: WorkerCategory) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 31),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="5",
                category=category,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(
                    SicknessEpisode(
                        episode_id="long",
                        started_on=date(2026, 1, 9),
                        ended_on=ended_on,
                    ),
                )
            ),
        )
    )


def _top_up(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_intg")), Decimal(0)
    )


@_CATEGORIES
def test_the_last_day_of_the_six_months_is_paid_in_full(
    category: WorkerCategory,
) -> None:
    """8 July adds a whole day to the top-up, 9 July nothing."""
    seventh, eighth, ninth = (
        _top_up(_july(date(2026, 7, day), category)) for day in (7, 8, 9)
    )

    assert eighth - seventh == _DAY
    assert ninth == eighth


def _march(*events: SicknessEpisode) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="3",
                category=WorkerCategory.OPERAIO,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _before_tax(result: PeriodResult) -> Decimal:
    """Return the gross less the absence and the worker's INPS share.

    Returns:
        The pay of the month before the tax.
    """
    off = sum(i.amount for i in result.pay_items if i.item_id.endswith("_abs"))
    (inps,) = (
        i.amount for i in result.pay_items if i.item_id.startswith("inps_employee_")
    )
    return result.period_gross - off - inps


def test_a_sickness_past_the_third_day_keeps_the_net_pay_whole() -> None:
    """The top-up is there, and the month is worth what the worked one is."""
    sick = _march(
        SicknessEpisode(
            episode_id="ten-days",
            started_on=date(2026, 3, 9),
            ended_on=date(2026, 3, 18),
            short_absence_exempt=False,
        )
    )

    assert _top_up(sick) > 0
    assert abs(_before_tax(sick) - _before_tax(_march())) <= Decimal("0.10")
