"""ABI renewal table p. 43 and coordinated text arts. 51, 114, pp. 129, 271.

The signed renewal prints nine monthly amounts from March 2026 for thirteen
months. Article 114 pays night overtime at 55%, and night work on a rest day
or holiday at 65%, using 1/360 of annual pay divided by 7.4 hours: monthly
pay / (360 * 7.4 / 13), rounded divisor 204.92. Four night hours for 3A1:
2,742.34 / 204.92 * 4 * 1.55 = 82.97; holiday night: * 1.65 = 88.32.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.inputs import PeriodState

pytestmark = pytest.mark.census("bancari-abi")

_TABLE = {
    "QD4": "5160.06",
    "QD3": "4396.88",
    "QD2": "3965.48",
    "QD1": "3743.21",
    "3A4": "3341.90",
    "3A3": "3059.49",
    "3A2": "2890.41",
    "3A1": "2742.34",
    "1e2A": "2479.45",
}


def _run(
    level: str,
    run: PayrollRun,
    *events: WorkEvent,
    hired: date = date(2025, 1, 1),
    ended: date | None = None,
    probation_until: date | None = None,
    weekly_hours: WeeklyHours | None = None,
    roles: frozenset[str] = frozenset(),
    paid_on: date | None = None,
    opening: PeriodState | None = None,
    contract: Apprentice | None = None,
) -> PeriodResult:
    """Calculate an ABI period without other wage elements.

    Returns:
        The calculated payroll period.
    """
    return ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=paid_on or date(run.year, run.month, 20),
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code=level,
                category=(
                    WorkerCategory.QUADRO
                    if level.startswith("QD")
                    else WorkerCategory.IMPIEGATO
                ),
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(
                    hired, ended, probation_until=probation_until
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=roles,
                weekly_hours=weekly_hours,
                full_time_weekly_hours=(
                    WeeklyHours(Decimal(37)) if weekly_hours else None
                ),
                pension_fund=NoPensionFund(),
                tfr_fund=no_tfr_fund(run.year),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
            opening_state=opening or fresh_tax_year(run.year),
        )
    )


@pytest.mark.parametrize("level", _TABLE)
def test_the_nine_signed_minima(level: str) -> None:
    """Renewal p. 43, March 2026: all nine stipendio amounts."""
    assert _run(level, PayrollRun.regular(2026, 3)).period_gross == Decimal(
        _TABLE[level]
    )


@pytest.mark.parametrize(
    ("level", "ordinary", "renewed", "arrears"),
    [
        ("QD4", "4575.56", "4911.48", "1679.60"),
        ("QD3", "3889.01", "4180.89", "1459.40"),
        ("QD2", "3483.38", "3760.45", "1385.35"),
        ("QD1", "3283.73", "3547.80", "1320.35"),
        ("3A4", "2906.90", "3156.90", "1250.00"),
        ("3A3", "2684.20", "2899.88", "1078.40"),
        ("3A2", "2535.88", "2739.63", "1018.75"),
        ("3A1", "2405.97", "2599.29", "966.60"),
        ("1e2A", "2175.31", "2350.10", "873.95"),
    ],
)
def test_the_signed_renewal_also_identifies_the_earlier_table(
    level: str, ordinary: str, renewed: str, arrears: str
) -> None:
    """July through November pays the old table plus separate arrears."""
    salary = load_ccnl("bancari-abi").level_by_code(level).base_salary
    assert salary.value_at(date(2023, 7, 1)) == Decimal(ordinary)
    assert salary.value_at(date(2023, 11, 30)) == Decimal(ordinary)
    assert salary.value_at(date(2023, 12, 1)) == Decimal(renewed)
    assert (Decimal(renewed) - Decimal(ordinary)) * 5 == Decimal(arrears)


def test_the_new_table_starts_in_march_not_february() -> None:
    """Renewal p. 43: 3A1 is 2,715.28 until March, then 2,742.34."""
    assert _run("3A1", PayrollRun.regular(2026, 2)).period_gross == Decimal("2715.28")
    assert _run("3A1", PayrollRun.regular(2026, 3)).period_gross == Decimal("2742.34")


def test_the_thirteenth_of_a_new_hire_counts_the_partial_month() -> None:
    """Art. 51 c. 2, p. 129: hire 31 August, five twelfths of 2,742.34."""
    assert _run(
        "3A1", PayrollRun.thirteenth(2026, 12), hired=date(2026, 8, 31)
    ).period_gross == Decimal("1142.64")


def test_the_thirteenth_accrues_on_resignation_in_probation() -> None:
    """Art. 41 c. 4, p. 112: 10 March counts as a month, 2,742.34 / 12.

    The single month of service in probation pays EUR 228.53 of Christmas pay.
    """
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        hired=date(2026, 3, 1),
        ended=date(2026, 3, 10),
        probation_until=date(2026, 5, 31),
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("extra_month_thirteenth_")
        ),
        Decimal(0),
    ) == Decimal("228.53")


def test_a_full_year_has_a_thirteenth_at_christmas() -> None:
    """Art. 51: 3A1 receives one month on the extra run, within 20 December."""
    result = _run("3A1", PayrollRun.thirteenth(2026, 12))
    assert result.period_gross == Decimal("2742.34")


@pytest.mark.parametrize(
    ("kind", "expected"),
    [
        (HolidayWorkKind.SUNDAY, "10.71"),
        (HolidayWorkKind.REST_DAY, "66.91"),
        (HolidayWorkKind.HOLIDAY, "69.59"),
    ],
    ids=["sunday-not-rest-day", "weekly-rest-worked", "holiday-worked"],
)
def test_ordinary_sunday_and_holiday_hours(
    kind: HolidayWorkKind, expected: str
) -> None:
    """Art. 115 cc. 3-5, p. 273: four hours at 13.3822, 20%, 125%, 130%."""
    event = HolidayWorkEvent(date(2026, 3, 8), hours=Decimal(4), kind=kind)
    result = _run("3A1", PayrollRun.regular(2026, 3), event)
    amounts = [item.amount for item in result.pay_items if "_evt0" in item.item_id]
    assert sum(amounts, Decimal(0)) == Decimal(expected)


@pytest.mark.parametrize(
    ("kind", "expected"),
    [(OvertimeKind.NIGHT, "82.97"), (OvertimeKind.NIGHT_HOLIDAY, "88.32")],
    ids=["night-55", "holiday-night-65"],
)
def test_night_overtime_by_its_own_tier(kind: OvertimeKind, expected: str) -> None:
    """Art. 114: 3A1, four hours, monthly 2742.34 over divisor 204.92."""
    event = OvertimeEvent(date(2026, 3, 12), Decimal(4), kind=kind)
    result = _run("3A1", PayrollRun.regular(2026, 3), event)
    amounts = [item.amount for item in result.pay_items if "_evt0" in item.item_id]
    assert sum(amounts, Decimal(0)) == Decimal(expected)


def test_a_standard_week_since_july_2024_uses_a_seven_point_four_hour_day() -> None:
    """Art. 108 c. 3, p. 255: 37 / 5 = 7.4 hours; 13 * 2742.34 / 360 = 99.03.

    Art. 114 c. 15 pays weekday overtime at 125% of that ordinary hour.
    One standard day's 7.4 hours beyond the week costs 123.79.
    """
    event = OvertimeEvent(date(2026, 3, 12), Decimal("7.4"), kind=OvertimeKind.WEEKDAY)
    result = _run("3A1", PayrollRun.regular(2026, 3), event)
    amounts = [item.amount for item in result.pay_items if "_evt0" in item.item_id]
    assert sum(amounts, Decimal(0)) == Decimal("123.79")


def test_saturday_overtime_takes_thirty_percent() -> None:
    """Art. 114 c. 15: 3A1, four Saturday hours at 130%.

    2,742.34 / 204.92 * 4 * 1.30 = 69.59.
    """
    event = OvertimeEvent(date(2026, 3, 14), Decimal(4), kind=OvertimeKind.SATURDAY)
    result = _run("3A1", PayrollRun.regular(2026, 3), event)
    amounts = [item.amount for item in result.pay_items if "_evt0" in item.item_id]
    assert sum(amounts, Decimal(0)) == Decimal("69.59")


def test_march_overtime_is_paid_in_april() -> None:
    """Art. 114 c. 16: paid in the month after the work.

    3A4, two weekday hours of March: 3,341.90 / 204.92 * 2 * 1.25 = 40.77,
    in a separate run of March competence paid in April.
    """
    march = _run("3A4", PayrollRun.regular(2026, 3))
    event = OvertimeEvent(date(2026, 3, 12), Decimal(2), kind=OvertimeKind.WEEKDAY)
    paid = _run(
        "3A4",
        PayrollRun.adjustment(2026, 3),
        event,
        paid_on=date(2026, 4, 20),
        opening=march.closing_state,
    )
    (overtime,) = [item for item in paid.pay_items if "_evt0" in item.item_id]
    assert paid.period_gross == overtime.amount == Decimal("40.77")
    assert overtime.payment_date == date(2026, 4, 20)
    assert (overtime.competence_period.year, overtime.competence_period.month) == (
        2026,
        3,
    )


@pytest.mark.parametrize(
    ("months", "base"),
    [(17, "2479.45"), (20, "2644.70")],
    ids=["level-below-whole", "net-of-the-destination"],
)
def test_apprentice_pay_before_and_after_eighteen_months(
    months: int, base: str
) -> None:
    """Art. 36 c. 1: from the 19th month the net of the destination level.

    Gross with the same taxable pay as the qualified 3A1: 2,742.34 * (1 -
    0.0919 - 0.00067) / (1 - 0.0584 - 0.00067) = 2,742.34 * 0.964397 =
    2,644.70; before, the Area unificata 2,479.45 whole.
    """
    result = _run(
        "3A1", PayrollRun.regular(2026, 3), contract=Apprentice(months_elapsed=months)
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("base_salary")
    ] == [Decimal(base)]
