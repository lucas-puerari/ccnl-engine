"""Area comunicazione: 180 hours of ferie, 16 of permits, 4 days of rest.

Signed text of 2018, PDF pages.

- Art. 32 (p. 28): "un periodo di ferie, con la retribuzione commisurata
  all'orario contrattuale pari a 180 ore", in twelfths, a fraction "superiore ai
  15 giorni" as a whole month.
- Art. 25 (p. 25): "permessi retribuiti pari a 16 ore per anno solare", the part
  not taken "direttamente retribuita al lavoratore entro il 31 gennaio".
- Art. 28 (pp. 27-28): the overtime banked with its premium in hours and 4% more,
  the hours left paid "al valore della retribuzione oraria vigente".
- Art. 30 (p. 28): "8 ore di permessi retribuiti aggiuntivi" in a year of flexible
  weeks over 40 hours; art. 39 (p. 41): the part time in proportion.
- Art. 59 (p. 51): "4 giorni di riposo compensativo retribuito (8 ore per regime
  di prestazione su 5 giorni e 6 ore e 40 minuti per prestazione su 6 giorni".
- Art. 60 (p. 52): the hour is the monthly pay over 173.

Level 4: 1,763.56 from July 2025, 1,808.56 from March 2026 (10.4541 an hour).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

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
from italian_payroll_engine.events import LeaveBucket, OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNL = "comunicazione-artigianato-confartigianato"
pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_FERIE, _ROL, _EX = LeaveBucket.FERIE, LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA


def _run(
    month: int,
    *left: LeaveBalance,
    hired: date = date(2025, 1, 1),
    end: date | None = None,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    fields: dict[str, Any] = {
        "roles": frozenset(),
        "category": WorkerCategory.OPERAIO,
    } | worker
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, end),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                **fields,
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(),
            opening_state=fresh_tax_year(2026, leave_balances=left),
        )
    )


def _twelfths(bucket: LeaveBucket, year: str, months: int) -> LeaveBalance:
    return LeaveBalance(bucket, 2026, Decimal(year) * months, Decimal(0))


def _paid(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.removeprefix("leave_").rsplit("_", 1)[0]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }


@pytest.mark.parametrize(
    ("worker", "year"),
    [
        ({}, ("22.5", "16", "32")),
        ({"category": WorkerCategory.IMPIEGATO}, ("22.5", "16", "32")),
        ({"hired": date(2010, 1, 1)}, ("22.5", "16", "32")),
        ({"full_time_week_days": 6}, ("27", "16", "26.67")),
        ({"roles": frozenset({"flessibilita_oltre_40"})}, ("22.5", "24", "32")),
        (
            {
                "weekly_hours": WeeklyHours(Decimal(20)),
                "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            },
            ("22.5", "8", "16"),
        ),
        ({"hired": date(2026, 3, 16)}, ("22.5", "16", "32")),
        ({"hired": date(2026, 3, 17)}, ("0", "0", "0")),
    ],
    ids=[
        "operaio",
        "impiegato",
        "ten-years",
        "six-days",
        "flexible",
        "half-time",
        "16-days",
        "15-days",
    ],
)
def test_the_year_of_leave(worker: dict[str, Any], year: tuple[str, str, str]) -> None:
    """180 hours are 22.5 days of eight or 27 of 6 h 40; a month is a twelfth."""
    accrued = {b.bucket: b.accrued * 12 for b in _run(3, **worker).leave_balances}

    expected = dict(zip((_FERIE, _ROL, _EX), map(Decimal, year), strict=True))
    assert {k: round(accrued.get(k, Decimal(0)), 2) for k in expected} == expected


@pytest.mark.parametrize(
    ("days", "ferie", "ex_hours", "ex_paid"),
    [
        (None, "22.5", "32", "167.27"),
        (6, "27", "26.66666666666666666666666667", "139.39"),
    ],
    ids=["five-days", "six-days"],
)
def test_the_leave_left_at_the_end(
    days: int | None, ferie: str, ex_hours: str, ex_paid: str
) -> None:
    """January to June: 90 hours of ferie, 940.87, and 8 of permits, 83.63.

    The four days of rest are 16 hours on five days, 13.33 on six.
    """
    result = _run(
        6,
        _twelfths(_FERIE, ferie, 5),
        _twelfths(_ROL, "16", 5),
        _twelfths(_EX, ex_hours, 5),
        hired=date(2026, 1, 1),
        end=date(2026, 6, 30),
        full_time_week_days=days,
    )

    assert _paid(result) == {
        "ferie": Decimal("940.87"),
        "rol": Decimal("83.63"),
        "ex_festivita": Decimal(ex_paid),
    }


def test_the_permits_of_the_year_before_are_paid_in_january() -> None:
    """16 hours of 1,763.56 / 173: 163.10; the days of rest stay in the balance."""
    left = (
        LeaveBalance(_ROL, 2025, Decimal(16) * 12, Decimal(0)),
        LeaveBalance(_EX, 2025, Decimal(32) * 12, Decimal(0)),
    )
    result = _run(1, *left)

    assert [i.amount for i in result.pay_items if i.amount == Decimal("163.10")] == [
        Decimal("163.10")
    ]
    assert result.period_gross == Decimal("1763.56") + Decimal("163.10")


@pytest.mark.parametrize(
    ("kind", "hours", "week"),
    [
        pytest.param(OvertimeKind.WEEKDAY, "11.232", 40, id="weekday"),
        pytest.param(OvertimeKind.NIGHT, "12.064", 40, id="night"),
        pytest.param(OvertimeKind.HOLIDAY, "12.48", 40, id="holiday"),
        pytest.param(OvertimeKind.NIGHT_HOLIDAY, "13.728", 40, id="holiday-night"),
        pytest.param(OvertimeKind.SUPPLEMENTARY, "9.152", 20, id="part-time"),
    ],
)
def test_eight_hours_in_the_bank(kind: OvertimeKind, hours: str, week: int) -> None:
    """8 x 1.35, 1.45, 1.50, 1.65 and 1.10, then 4% more; nothing is paid at once."""
    hours_of: dict[str, Any] = {
        "weekly_hours": WeeklyHours(Decimal(week)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }
    extra = OvertimeEvent(date(2026, 3, 10), Decimal(8), kind=kind, banked=True)
    result = artisan(extra, **hours_of)
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)

    assert bank.accrued == Decimal(hours)
    assert result.period_gross == artisan(**hours_of).period_gross


def test_the_bank_left_is_paid_in_december() -> None:
    """11.232 hours at 1,848.56 / 173 = 10.6853, the hour of December."""
    left = LeaveBalance(LeaveBucket.BANCA_ORE, 2026, Decimal("11.232") * 12, Decimal(0))

    assert _paid(_run(12, left))["banca_ore"] == Decimal("120.02")
