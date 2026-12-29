"""Chimica: a month of hire or end, the shift workers and the apprentices.

Text of 19 July 2018.  Art. 16 point 1 b (PDF p. 71): "Ai lavoratori che abbiano
prestato la loro opera per un periodo inferiore ad un mese [...] verrà detratta
la retribuzione afferente le ore non lavorate", an hour being 1/175 of the
month.  D1, 2,360.26 to June 2026 and 2,420.26 from July, days of 8 hours:

- to 12 February: 11 days left out of 20, 88 hours; 87 x 2,360.26 / 175 =
  1,173.39;
- from Monday 2 February: no working day left out, the whole 2,360.26;
- from 16 July: 11 days out, 87 hours: 87 x 2,420.26 / 175 = 1,203.21;
- to 10 September: 14 days out of 22 leave 63 hours for the 64 worked: "in base
  alle ore effettivamente lavorate" (same page) keeps 64, 885.12.

Art. 11 (p. 55) pays the holiday on a Sunday to the day workers and the turni
2x5 and 2x6 alone.  25 April stays paid to all by law (L. 260/1949 art. 5): in
2027 it is a Sunday, 2,420.26 / 25 = 96.81, with the average shift premium of
art. 10 (p. 54) 2,759.10 / 25 = 110.36 on the 3x5, 2,517.07 / 25 = 100.68 on the
2x7, 2,855.91 / 25 = 114.24 on the 3x7.

Art. 3 A 7 (pp. 16-17): "Agli apprendisti non si applica quanto previsto
dall'art. 15 punto 5) e quindi per gli stessi non è previsto l'EDR".  The minimo
of category D from July 2027 is 2,098.03 (renewal
of 15 April 2025, PDF p. 48) and the EDR of D1 is 26.00.  The Fibre and the
Abrasivi have the minimi of their own tables (Federchimica, July 2026, pp. 1-2):
E 1,830.87 and 1,735.79, D 1,998.03 and 1,828.44; none is published for July 2027.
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
    PeriodInput,
)
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.chimica_cases import CCNL, HIRED, month
from tests.knowledge.italian_payroll_engine.turismo_cases import amount

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")


@pytest.mark.parametrize(
    ("number", "hired", "ended", "gross"),
    [
        pytest.param(2, HIRED, date(2026, 2, 12), "1173.39", id="end-of-february"),
        pytest.param(2, date(2026, 2, 2), None, "2360.26", id="hired-on-monday"),
        pytest.param(7, date(2026, 7, 16), None, "1203.21", id="hired-in-july"),
        pytest.param(9, HIRED, date(2026, 9, 10), "885.12", id="hours-worked"),
    ],
)
def test_a_part_month_loses_the_hours_not_worked(
    number: int, hired: date, ended: date | None, gross: str
) -> None:
    """The pay of the month less 1/175 for each hour not worked."""
    result = month(number, hired=hired, ended=ended)

    assert amount(result, f"base_salary_2026-{number:02d}-regular") == Decimal(gross)


@pytest.mark.parametrize(
    ("absent", "left"),
    [
        pytest.param(1, "1203.21", id="one-day"),
        pytest.param(5, "774.48", id="five-days"),
        pytest.param(11, "110.64", id="one-worked"),
        pytest.param(12, "0.00", id="none-worked"),
    ],
)
def test_a_hire_and_an_absence_of_one_month_count_together(
    absent: int, left: str
) -> None:
    """Hired 16 July, then away: as if employed and away since the 1st.

    11 weekdays are before the hire, half of the 23 of July.  One day away more
    leaves 88 hours worked, over the 87 of the month less its half: 87 x
    2,420.26 / 175.  Five leave seven days of 8 hours, 56 x 13.83006 = 774.48;
    eleven leave one, 110.64.
    """
    days = [d for n in range(16, 32) if (d := date(2026, 7, n)).weekday() < 5]
    away = tuple(AbsenceEvent(d, Decimal(8), no_pay_due=True) for d in days[:absent])
    result = month(7, hired=date(2026, 7, 16), events=away)
    withheld = sum(
        (i.amount for i in result.pay_items if i.kind == "absence_deduction"),
        Decimal(0),
    )

    assert result.period_gross - withheld == Decimal(left)


@pytest.mark.parametrize(
    ("absent", "left"),
    [
        pytest.param(0, "621.09", id="none-away"),
        pytest.param(1, "621.09", id="one-day"),
        pytest.param(5, "406.72", id="five-days"),
        pytest.param(11, "74.80", id="one-worked"),
        pytest.param(12, "0.00", id="none-worked"),
    ],
)
def test_a_part_timer_hired_inside_the_month_and_away(absent: int, left: str) -> None:
    """20 hours of 40, hired 16 July, away days of 4 hours: half of the above.

    1,210.13 a month, 13.83 an hour on 87.5: the 11 weekdays before the hire
    are 44 hours, 43.5 x 1,210.13 / 87.5 = 601.61.  One day away leaves 44
    hours worked, over those 43.5; five leave 28 hours, 387.24; eleven leave
    4, 55.32.  To these the hours of reduction paid by the month (art. 3 D 17)
    add 78.37 / 2 x 43.5 / 87.5 = 19.48, unless no day is worked.
    """
    days = [d for n in range(16, 32) if (d := date(2026, 7, n)).weekday() < 5]
    result = month(
        7,
        hired=date(2026, 7, 16),
        events=tuple(
            AbsenceEvent(d, Decimal(4), no_pay_due=True) for d in days[:absent]
        ),
        employment={
            "weekly_hours": WeeklyHours(Decimal(20)),
            "full_time_weekly_hours": WeeklyHours(Decimal(40)),
        },
    )
    withheld = sum(
        (i.amount for i in result.pay_items if i.kind == "absence_deduction"),
        Decimal(0),
    )

    assert result.period_gross - withheld == Decimal(left)


def _on_the_run(
    year: int, number: int, sector: str | None = None, **facts: object
) -> PeriodResult:
    worker = {
        "ccnl_id": CCNL,
        "level_code": "D1",
        "contract_type": Permanent(),
        "employment_period": EmploymentPeriod(HIRED),
        "seniority": SeniorityFact.since(HIRED, SenioritySource.EMPLOYER_RECORDS),
        "pension_fund": NoPensionFund(),
        **facts,
    }
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, number),
            payment_date=date(year, number, 27),
            employment=Employment(**worker),  # type: ignore[arg-type]
            employer=EmployerProfile(
                headcount=Headcount(50), second_level_premium=True, subsector=sector
            ),
        )
    )


@pytest.mark.parametrize(
    ("role", "november", "april"),
    [
        pytest.param(None, "96.81", "96.81", id="day"),
        pytest.param("turno_semicontinuo", "0", "110.36", id="3x5-3x6"),
        pytest.param("turno_2x7", "0", "100.68", id="2x7"),
        pytest.param("turno_3x7", "0", "114.24", id="3x7"),
    ],
)
def test_the_shifts_keep_the_holidays_of_the_law_alone(
    role: str | None, november: str, april: str
) -> None:
    """1 November 2026 and 25 April 2027 are Sundays."""
    roles = frozenset() if role is None else frozenset({role})
    contractual = _on_the_run(2026, 11, roles=roles)
    statutory = _on_the_run(2027, 4, roles=roles)

    assert contractual.period_gross == Decimal("2420.26") + Decimal(november)
    assert statutory.period_gross == Decimal("2420.26") + Decimal(april)


@pytest.mark.parametrize(
    ("roles", "code"),
    [
        pytest.param(None, "sunday_holiday_shift_unknown", id="not-stated"),
        pytest.param(
            frozenset({"turno_semicontinuo"}), "sunday_holiday_rest_day", id="3x5-3x6"
        ),
        pytest.param(frozenset(), None, id="day"),
    ],
)
def test_the_run_names_the_shift_it_does_not_know(
    roles: frozenset[str] | None, code: str | None
) -> None:
    """A shift not stated is paid as a day worker, and the run says so."""
    codes = {
        i.code
        for i in _on_the_run(2026, 11, roles=roles).issues
        if i.code.startswith("sunday_holiday")
    }

    assert codes == ({code} if code else set())


@pytest.mark.parametrize(
    ("contract", "edr", "gross"),
    [
        pytest.param(
            Apprentice(months_elapsed=30, programme_months=36),
            None,
            "2098.03",
            id="apprentice",
        ),
        pytest.param(Permanent(), "26.00", "2506.26", id="qualified"),
    ],
)
def test_the_apprentices_have_no_edr(
    contract: Apprentice | Permanent, edr: str | None, gross: str
) -> None:
    """July 2027, D1: 2,480.26 and 26.00 of EDR for the qualified worker alone."""
    result = _on_the_run(2027, 7, contract_type=contract, roles=frozenset())
    paid = [i.amount for i in result.pay_items if i.item_id.startswith("allowance_EDR")]

    assert paid == ([] if edr is None else [Decimal(edr)])
    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("sector", "elapsed", "minimo"),
    [
        pytest.param("fibre", 2, "1830.87", id="fibre-first"),
        pytest.param("fibre", 8, "1998.03", id="fibre-second"),
        pytest.param("abrasivi", 2, "1735.79", id="abrasivi-first"),
        pytest.param("abrasivi", 8, "1828.44", id="abrasivi-second"),
    ],
)
def test_the_apprentices_of_a_sector_have_its_minimo(
    sector: str, elapsed: int, minimo: str
) -> None:
    """Destination D1, twelve months, in September 2026: E, then D."""
    contract = Apprentice(elapsed, programme_months=12)
    result = month(9, sector=sector, employment={"contract_type": contract})

    assert result.period_gross == Decimal(minimo)


@pytest.mark.parametrize(
    ("sector", "in_june", "in_july"),
    [("fibre", "1998.03", "1998.03"), ("abrasivi", "1828.44", "2230.70")],
    ids=["fibre", "abrasivi"],
)
def test_the_apprentices_of_a_sector_wait_for_july_2027(
    sector: str, in_june: str, in_july: str
) -> None:
    """The minimo of D of July 2026 stays, not payable from July 2027.

    The Abrasivi add the gratifica feriale of July, 22% of 1,828.44, 402.26.
    """
    contract = Apprentice(months_elapsed=30, programme_months=36)
    june, july = (
        _on_the_run(2027, n, sector, contract_type=contract, roles=frozenset())
        for n in (6, 7)
    )

    assert june.period_gross == Decimal(in_june)
    assert july.period_gross == Decimal(in_july)
    awaited = f"{CCNL}/sector_tables_july_2027"
    assert [awaited in [b.detail for b in r.blockers] for r in (june, july)] == [
        False,
        True,
    ]


def test_an_end_and_an_absence_of_the_same_days_pay_the_same() -> None:
    """13-28 February not worked: 88 hours are 1,186.87, 1,173.39 are left."""
    absence = AbsenceEvent(
        date(2026, 2, 13), Decimal(88), end_date=date(2026, 2, 28), no_pay_due=True
    )
    result = month(2, events=(absence,))
    withheld = [i.amount for i in result.pay_items if i.kind == "absence_deduction"]

    assert withheld == [Decimal("1186.87")]
    assert result.period_gross - withheld[0] == Decimal("1173.39")
