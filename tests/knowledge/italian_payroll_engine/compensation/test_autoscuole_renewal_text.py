"""Autoscuole, the renewal of 18 November 2026 (pp. 8-9, page images).

Art. 52, "Nuovo minimo tabellare dal 1/11/2026": Quadri 2.247,75, 5°
1.845,82, 4° 1.649,81, 3° 1.566,83, 2° 1.511,98, 1° 1.340,20, each the total
with the contingenza and the EDR; the quadro adds 25,82 of indennità di
funzione (art. 6).

Una tantum: "900,00 euro al quarto livello da erogare con le mensilità di
gennaio 2027 con importo di euro 500,00 e i restanti 400,00 euro con la
mensilità di marzo 2027"; the other levels by the table of p. 9, in the same
shares: level 3 833,33 x 5/9 = 462,96 and 370,37.  The clause names no period
and no reduction: the whole amount to the worker in service in the month of the
installment, in proportion to the part-time hours (art. 42).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.rules import una_tantum_events
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent

_ID = "autoscuole-unasca"
_HIRED = date(2025, 11, 3)
_ALWAYS = date(2020, 1, 1)
_FUNDS = frozenset({"fondo_est", "ente_bilaterale"})


def _monthly_pay(level: str, month: int) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(10), contractual_funds=_FUNDS),
        )
    )
    return sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith(("base_salary", "allowance"))
        ),
        Decimal(0),
    )


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("level", "october", "november"),
    [
        ("Q", "2066.16", "2273.57"),
        ("5", "1684.04", "1845.82"),
        ("4", "1509.81", "1649.81"),
        ("3", "1437.20", "1566.83"),
        ("2", "1388.57", "1511.98"),
        ("1", "1236.50", "1340.20"),
    ],
)
def test_the_totals_of_art_52(level: str, october: str, november: str) -> None:
    """The month before pays the table of 2022, November the new one."""
    paid = (_monthly_pay(level, 10), _monthly_pay(level, 11))

    assert paid == (Decimal(october), Decimal(november))


def _events(
    month: int,
    level: str = "4",
    hired: date = _ALWAYS,
    ended: date | None = None,
    hours: str = "39",
) -> tuple[ArrearsEvent, ...]:
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2027, month=month),
            payment_date=date(2027, month, 27),
            level_code=level,
            employment_period=EmploymentPeriod(hired, ended),
            weekly_hours=WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=WeeklyHours(Decimal(39)),
            contract_type=Permanent(),
            category=None,
            prior_year=PriorYearTaxFacts(),
            una_tantum_reduced_months=None,
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
        ),
    )
    events, _ = una_tantum_events(request, load_ccnl(_ID), RunKind.REGULAR)
    return events


def _una_tantum(
    month: int,
    level: str = "4",
    hired: date = _ALWAYS,
    ended: date | None = None,
    hours: str = "39",
) -> Decimal:
    events = _events(month, level, hired, ended, hours)
    return sum((e.amount for e in events), Decimal(0))


@pytest.mark.census("autoscuole-unasca")
def test_level_four_is_paid_500_and_400() -> None:
    """January 500, February nothing, March 400."""
    paid = [_una_tantum(month) for month in (1, 2, 3)]

    assert paid == [Decimal(500), Decimal(0), Decimal(400)]


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("level", "total"),
    [
        ("Q", "1333.33"),
        ("5", "1040.00"),
        ("4", "900.00"),
        ("3", "833.33"),
        ("2", "793.33"),
        ("1", "666.66"),
    ],
)
def test_the_two_installments_make_the_table(level: str, total: str) -> None:
    """January and March together are the amount of the level on p. 9."""
    assert _una_tantum(1, level) + _una_tantum(3, level) == Decimal(total)


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("hired", "ended", "hours", "paid"),
    [
        (date(2025, 6, 1), None, "39", "500"),
        (date(2025, 6, 1), None, "19.5", "250"),
        (date(2026, 11, 2), None, "39", "500"),
        (date(2027, 1, 31), None, "39", "500"),
        (_ALWAYS, date(2027, 1, 1), "39", "500"),
        (date(2027, 2, 1), None, "39", "0"),
        (_ALWAYS, date(2026, 12, 31), "39", "0"),
    ],
    ids=[
        "hired-2025",
        "half-time",
        "after-the-vacancy",
        "last-day",
        "leaves-in-january",
        "hired-later",
        "gone-before",
    ],
)
def test_the_whole_amount_to_the_worker_in_service(
    hired: date, ended: date | None, hours: str, paid: str
) -> None:
    """January 2027 at level 4: 500, whatever the hire; half at half time."""
    assert _una_tantum(1, hired=hired, ended=ended, hours=hours) == Decimal(paid)


def test_the_arrears_of_a_worker_hired_after_the_vacancy() -> None:
    """Taxed with the run: no earlier month; hired in 2025, October 2026."""
    late = _events(1, hired=date(2026, 11, 2))
    vacancy = _events(1, hired=date(2025, 6, 1))

    assert [e.reference_period for e in late] == [PeriodId(2027, 1)]
    assert [e.reference_period for e in vacancy] == [PeriodId(2026, 10)]


def _notices(hired: date, month: int = 1) -> list[CalculationIssue]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, month),
            payment_date=date(2027, month, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(10), contractual_funds=_FUNDS),
        )
    )
    return [i for i in result.issues if i.code == "una_tantum_hire_share_unstated"]


@pytest.mark.census("autoscuole-unasca")
def test_a_run_warns_of_a_hire_within_the_vacancy() -> None:
    """From 1 January 2024 on, later hires too; not before, nor in February."""
    (notice,) = _notices(date(2024, 1, 1))
    later = _notices(date(2026, 11, 2))

    assert (notice.blocks, notice.status) == (False, CalculationStatus.PROVISIONAL)
    assert "in proportion to the months of service" in notice.message
    assert len(later) == 1
    assert _notices(date(2023, 12, 31)) == _notices(date(2024, 1, 1), 2) == []
