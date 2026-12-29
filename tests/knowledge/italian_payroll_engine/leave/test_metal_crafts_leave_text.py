"""Area Meccanica artigianato: the ferie, the permits and those left.

EBNA print of 2026, PDF pages.

- Art. 18 ter (pp. 110-112): "4 settimane", 20 days on five days a week and 24 on
  six; "4 settimane più 5 giorni retribuiti" for the impiegati past 18 years; a
  twelfth for each month, "la frazione di mese superiore ai 15 giorni" as a month.
- Art. 18: 32 hours in place of the abolished holidays, those not taken by April of
  the next year paid.  Art. 19: 16 hours of permits, 8 more past 40 flexible hours;
  Orafi and Odontotecnica 8 more past 48.

Level 4 in March 2026, hired in January 2020: 1,656.98 + 65.16 = 1,722.14, / 173 =
9.954566 an hour; in December 1,742.14 and 10.070173.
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
    PeriodInput,
)
from italian_payroll_engine.events import LeaveBucket, LeaveTakenEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    HALF_TIME,
    METAL_CRAFTS,
    crafts_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_HIRED = date(2020, 1, 1)
_ROL, _EX, _BANK = LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA, LeaveBucket.BANCA_ORE
_IMPIEGATO = WorkerCategory.IMPIEGATO


def _since(year: int, month: int, day: int = 1) -> EmploymentPeriod:
    return EmploymentPeriod(date(year, month, day))


def _year(result: PeriodResult) -> dict[str, Decimal]:
    return {
        str(b.bucket): round(b.accrued * 12, 2)
        for b in result.leave_balances
        if b.accrued
    }


@pytest.mark.parametrize(
    ("worker", "ferie"),
    [
        ({}, 20),
        ({"full_time_week_days": 6}, 24),
        ({"employment_period": _since(2005, 1)}, 20),
        ({"category": _IMPIEGATO, "employment_period": _since(2008, 4)}, 20),
        ({"category": _IMPIEGATO, "employment_period": _since(2008, 2)}, 25),
        (
            {
                "category": _IMPIEGATO,
                "employment_period": _since(2008, 2),
                "full_time_week_days": 6,
            },
            29,
        ),
        ({"contract_type": Apprentice(months_elapsed=20, track="operai")}, 20),
    ],
    ids=[
        "five-days",
        "six-days",
        "operaio-of-21-years",
        "impiegato-of-almost-18-years",
        "impiegato-past-18-years",
        "impiegato-past-18-years-on-six-days",
        "apprentice",
    ],
)
def test_the_leave_of_a_year(worker: dict[str, Any], ferie: int) -> None:
    """A twelfth in the month of the days, of the 16 hours and of the 32."""
    assert _year(crafts_run(**worker)) == {
        "ferie": ferie,
        "rol": 16,
        "ex_festivita": 32,
    }


@pytest.mark.parametrize(
    ("sector", "role", "hours"),
    [
        ("metalmeccanica", "flessibilita_oltre_40", 24),
        ("metalmeccanica", "flessibilita_oltre_48", 16),
        ("orafi", "flessibilita_oltre_40", 16),
        ("orafi", "flessibilita_oltre_48", 24),
    ],
)
def test_the_permits_past_forty_flexible_hours(
    sector: str, role: str, hours: int
) -> None:
    """Eight hours a year more; the 48 hours are of the other sectors."""
    result = crafts_run(sector=sector, roles=frozenset({role}))

    assert _year(result)["rol"] == hours


@pytest.mark.parametrize(
    ("day", "accrued"), [(16, {"ferie", "rol", "ex_festivita"}), (17, set())]
)
def test_the_first_month(day: int, accrued: set[str]) -> None:
    """Hired on 16 and 17 March: 16 and 15 days of the month."""
    result = crafts_run(employment_period=_since(2026, 3, day))

    assert set(_year(result)) == accrued


def test_the_permits_of_a_part_time() -> None:
    """The hours by the ratio, the days of ferie whole."""
    assert _year(crafts_run(**HALF_TIME)) == {
        "ferie": 20,
        "rol": 8,
        "ex_festivita": 16,
    }


def _month(month: int, *left: LeaveBalance) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=METAL_CRAFTS,
                level_code="4",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(10), subsector="metalmeccanica"
            ),
            opening_state=fresh_tax_year(2026, leave_balances=left),
        )
    )


def _left(bucket: LeaveBucket, twelfths: int, year: int = 2026) -> LeaveBalance:
    return LeaveBalance(bucket, year, Decimal(twelfths), Decimal(0))


@pytest.mark.parametrize(("month", "paid"), [(3, []), (4, ["79.64"]), (5, [])])
def test_the_abolished_holidays_of_the_year_before(month: int, paid: list[str]) -> None:
    """Eight hours of 2025, 8 x 9.954566, with the pay of April."""
    result = _month(month, _left(_EX, 8 * 12, 2025))

    assert amounts(result, "leave_") == [Decimal(p) for p in paid]


def test_the_permits_and_the_bank_are_paid_in_december() -> None:
    """The 16 hours of 2026 and ten of the bank at 10.070173; not the 32 hours."""
    result = _month(12, _left(_ROL, 176), _left(_EX, 352), _left(_BANK, 120))

    assert amounts(result, "leave_rol") == [Decimal("161.12")]
    assert amounts(result, "leave_banca_ore") == [Decimal("100.70")]
    assert amounts(result, "leave_ex_festivita") == []


@pytest.mark.parametrize("week_days", [5, 6])
@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, _IMPIEGATO])
def test_the_leave_left_at_the_end(week_days: int, category: WorkerCategory) -> None:
    """The twelfth of March: 20 / 12 days of 79.6365, or 24 / 12 of 66.3638.

    16 / 12 and 32 / 12 hours of 9.954566.
    """
    period = EmploymentPeriod(_HIRED, date(2026, 3, 31), TerminationCause.RESIGNATION)
    result = crafts_run(
        employment_period=period, full_time_week_days=week_days, category=category
    )

    assert [amounts(result, f"leave_{b}")[0] for b in ("ferie", _ROL, _EX)] == [
        Decimal(p) for p in ("132.73", "13.27", "26.55")
    ]


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, _IMPIEGATO])
@pytest.mark.parametrize(
    ("first", "month", "days"),
    [(date(2026, 12, 7), 12, 4), (date(2026, 11, 9), 11, 5)],
    ids=["with-the-immacolata", "no-holiday"],
)
def test_a_holiday_in_a_week_of_leave(
    first: date, month: int, days: int, category: WorkerCategory
) -> None:
    """Pp. 110-111: the holidays in the leave "non sono computabili come ferie".

    The caller states the days without it, four in the week of 8 December: the fifth
    stays in the balance and the month does not move.
    """
    taken = LeaveTakenEvent(first, LeaveBucket.FERIE, Decimal(days))
    result = crafts_run(taken, month=month, category=category)
    (ferie,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE]

    assert ferie.taken_twelfths == 12 * days
    assert (
        result.period_gross == crafts_run(month=month, category=category).period_gross
    )
