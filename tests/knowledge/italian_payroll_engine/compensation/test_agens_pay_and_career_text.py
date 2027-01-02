"""Railway agreement of 22 May 2025, arts. 6, 19, 21, 26 and 68-71: pay and career.

Table of art. 68 point 3 (PDF p. 117), increments of art. 69 (p. 118), function
allowance of art. 71 (p. 120) and lowest professional pay of art. 72 (p. 121).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    HigherDuties,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.agens_cases import added, notices, run

pytestmark = pytest.mark.census("trasporto-ferroviario-agens")
_OLD = date(2005, 1, 1)

#: Level, minimum of June 2026, increment, function and professional pay.
_TABLE = """
Q1 2826.07 47.19 250.00 329.02
Q2 2483.02 38.27 130.00 279.10
A 2401.34 35.95 0 212.52
B1 2286.99 33.62 0 104.02
B2 2188.97 31.77 0 104.02
B3 2156.31 31.30 0 104.02
C1 2107.30 29.91 0 64.00
C2 2074.62 29.45 0 64.00
D1 2041.95 28.42 0 55.00
D2 1976.62 25.64 0 55.00
D3 1943.94 25.22 0 55.00
E1 1911.26 24.34 0 22.00
E2 1829.60 22.66 0 22.00
E3 1796.91 22.26 0 22.00
F1 1666.23 18.58 0 15.00
F2 1633.56 18.22 0 15.00
"""


@pytest.mark.parametrize("row", _TABLE.split("\n")[1:-1])
def test_the_month_with_every_increment(row: str) -> None:
    """Seven increments at most (art. 69 point 2), for a worker hired in 2005."""
    level, *amounts = row.split()
    minimum, step, function, professional = map(Decimal, amounts)

    result = run(level, hired=_OLD, roles=None)

    assert result.period_gross == minimum + 7 * step + function + professional


@pytest.mark.parametrize(
    ("month", "gross"), [(3, "3009.01"), (9, "3076.07")], ids=["march", "september"]
)
def test_the_extra_month_has_the_function_allowance(month: int, gross: str) -> None:
    """Art. 70 point 1 (p. 119): Q1, 3,076.07 or 3,009.01 and 329.02, one twelfth.

    The thirteenth of December 2026 is 2,826.07 + 250.00 + 329.02 = 3,405.09.
    """
    result = run("Q1", 12, kind="thirteenth")

    assert result.period_gross == Decimal("3405.09")
    assert run("Q1", month).period_gross == Decimal(gross) + Decimal("329.02")


@pytest.mark.parametrize(
    ("since", "gross"),
    [(date(2024, 9, 1), "2168.07"), (date(2024, 9, 2), "2138.62")],
    ids=["two-years", "a-day-less"],
)
def test_the_fixed_term_before_counts(since: date, gross: str) -> None:
    """Art. 19 point 9 (p. 26): the months of the fixed term are service.

    Hired for good in January 2026, recognised from September 2024: the first
    increment, 29.45, from the month after the two years (art. 69 point 3).
    """
    service = SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS)

    result = run(worker={"seniority": service})

    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("training", "gross"), [(36, "2168.07"), (24, "2138.62")], ids=["36", "24"]
)
def test_the_training_counts_past_the_twenty_fourth_month(
    training: int, gross: str
) -> None:
    """Art. 21 point 9 (p. 31): 36 months of training are 12 for the increments."""
    service = SeniorityFact(
        months=12,
        as_of=date(2026, 8, 31),
        source=SenioritySource.EMPLOYER_RECORDS,
        apprenticeship_months=training,
    )

    result = run(worker={"seniority": service})

    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("level", "track", "months", "gross"),
    [
        ("C2", "professional_standard_c2", 6, "2096.95"),
        ("C2", "professional_standard_c2", 24, "2138.62"),
        ("C2", "professional_certificate_c2", 6, "2138.62"),
        ("B3", "professional_standard_b3", 6, "2171.30"),
    ],
    ids=["below", "last-year", "certificate", "b3-below"],
)
def test_the_position_of_an_apprentice(
    level: str, track: str, months: int, gross: str
) -> None:
    """Art. 21 point 7 (p. 31): the top of the group below for 24 months.

    D1 2,041.95 + 55.00, C2 2,074.62 + 64.00, C1 2,107.30 + 64.00.
    """
    year, month = divmod(2026 * 12 + 8 - months, 12)
    worker = {
        "contract_type": Apprentice(months_elapsed=months, track=track),
        "employment_period": EmploymentPeriod(date(year, month + 1, 1)),
    }

    assert run(level, roles=None, worker=worker).period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("level", "months"),
    [
        ("F2", 48),
        ("E3", 24),
        ("E2", 36),
        ("D3", 48),
        ("D2", 48),
        ("C2", 60),
        ("B3", 48),
        ("B2", 48),
    ],
)
def test_the_time_in_a_position(level: str, months: int) -> None:
    """Art. 26 (pp. 38-46): two to five years, then the run names the passage."""
    year, month = divmod(2026 * 12 + 8 - months, 12)
    reached = run(
        level, hired=_OLD, worker={"level_started_on": date(year, month + 1, 1)}
    )
    early = run(
        level, hired=_OLD, worker={"level_started_on": date(year, month + 2, 1)}
    )

    assert "level_passage_reached" in notices(reached)
    assert "level_passage_reached" not in notices(early)


def test_the_duties_of_a_higher_level() -> None:
    """Art. 26 point 1.3 (p. 37): C2 on the duties of B3.

    2,156.31 + 104.02 - (2,074.62 + 64.00) = 121.71, the increments unchanged.
    """
    duties = HigherDuties("B3", date(2026, 9, 1), replaces_absent=True)
    acting = run(hired=date(2015, 1, 1), worker={"higher_duties": (duties,)})

    gain = acting.period_gross - run(hired=date(2015, 1, 1)).period_gross

    assert gain == Decimal("121.71")


@pytest.mark.parametrize(
    ("level", "roles", "dues"),
    [("C2", (), "11.76"), ("Q1", (), "17.35"), ("B1", ("train_driver",), "13.73")],
    ids=["c2", "q1", "driver"],
)
def test_the_dues_of_the_union(level: str, roles: tuple[str, ...], dues: str) -> None:
    """Art. 6 point 4 (p. 13): 0.55% of minimum, increments and professional pay.

    2,138.62, 3,155.09 (without the 250.00 of art. 71) and 2,495.95.
    """
    delegated = {"union_dues_from": date(2026, 1, 1)}
    member = run(level, roles=roles, worker=delegated)

    assert run(level, roles=roles).period_net - member.period_net == Decimal(dues)


def test_the_fourteenth_holds_the_professional_pay() -> None:
    """Art. 70 point 1 (p. 119): B1 train driver, 2,286.99 + 7 x 33.62 + 208.96."""
    result = run("B1", 6, kind="fourteenth", roles={"train_driver"}, hired=_OLD)

    assert result.period_gross == Decimal("2731.29")


def test_the_move_to_another_site_is_paid_once() -> None:
    """Art. 51 point 4 (p. 106): 100.00 when the company asks for the move."""
    paid = BonusEvent(date(2026, 9, 30), amount=Decimal(100))

    assert added(events=(paid,)) == Decimal("100.00")


def test_the_fourteenth_is_on_the_pay_of_june() -> None:
    """Art. 70 point 2 (p. 119): "in godimento al 30 giugno di ciascun anno".

    The increment that starts on 1 July, 29.45, is in the pay of July and not in
    the fourteenth paid on the 27th: 2,074.62 + 64.00.
    """
    hired = date(2024, 6, 15)

    assert run(month=7, hired=hired).period_gross == Decimal("2168.07")
    assert run(month=6, kind="fourteenth", hired=hired).period_gross == Decimal(
        "2138.62"
    )


@pytest.mark.parametrize(
    ("hired", "gross"),
    [
        (date(2025, 7, 1), "2138.62"),
        (date(2026, 1, 1), "1069.31"),
        (date(2026, 1, 16), "1069.31"),
        (date(2026, 1, 20), "891.10"),
    ],
    ids=["twelve", "six", "sixteen-days", "twelve-days"],
)
def test_the_twelfths_of_the_fourteenth(hired: date, gross: str) -> None:
    """Art. 70 point 3 (p. 119): the twelve months before, past fifteen days.

    Five twelfths, line by line: 864.43 of the minimum and 26.67 of art. 72.
    """
    result = run(month=6, kind="fourteenth", hired=hired)

    assert result.period_gross == Decimal(gross)


def test_the_days_of_the_extra_months() -> None:
    """Art. 68 point 2 (p. 116): by 15 December and by 27 July."""
    params = load_ccnl("trasporto-ferroviario-agens").parameters

    days = (params.thirteenth_payment_day, params.fourteenth_payment_day)
    assert [(d.month, d.day) for d in days if d] == [(12, 15), (7, 27)]
