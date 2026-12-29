"""Chimica-farmaceutica: ferie, permits, and the leave left at the end.

Text of 19 July 2018 (PDF 614506cd0a95):

- art. 12 (p. 56): 5 days for the ex festività, 40 hours; 68 hours of
  reduction, 76 on 3x5 and 3x6, who have 2 rest days more; Abrasivi (p. 214)
  4 days, 32 hours, and 64; Lubrificanti e GPL (p. 263) 40, and 68 or 72;
- art. 13 (pp. 57-58): 4 weeks, 5 past 10 years; Lubrificanti e GPL 4 weeks
  and 3 days past 10 years, 5 weeks and 2 days past 18; quadri, impiegati and
  qualifiche speciali of 31 August 1990, 5 weeks and 2 days;
- art. 13 points 10-11 (p. 58): the ferie left "nella misura della
  retribuzione globale di fatto", those taken in excess repaid.  A day is 8
  hours (art. 8 E, p. 44) of 1/175: D1, 2,420.26 x 8 / 175 = 110.6405.
- art. 30 (p. 85): 15 days of marriage leave on full pay, for the operai less
  the INPS allowance.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    InsuredPermitKind,
    LeaveBucket,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    TerminationCause,
    WorkerCategory,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.chimica_cases import CCNL, month
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_OFFICE, _MANUAL = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO


def _yearly(result: PeriodResult, bucket: LeaveBucket) -> Decimal:
    """Return the yearly amount: the twelfths a month adds to the balance.

    Returns:
        Hours of a permit bucket, days of ferie; none without a balance.
    """
    balances = result.closing_state.accrual.leave.balances
    return sum((b.accrued_twelfths for b in balances if b.bucket is bucket), Decimal(0))


@pytest.mark.parametrize(
    ("level", "sector", "role", "reduction", "former"),
    [
        ("D1", None, None, 68, 40),
        ("D1", None, "turno_semicontinuo", 76, 56),
        ("D1", None, "turno_3x7", 0, 0),
        ("D1", "fibre", "turno_semicontinuo", 76, 56),
        ("D1", "abrasivi", None, 64, 32),
        ("D1", "abrasivi", "turno_semicontinuo", 64, 48),
        ("D", "lubrificanti", None, 68, 40),
        ("D", "lubrificanti", "turno_semicontinuo", 72, 40),
        ("D", "lubrificanti", "turno_3x7", 0, 0),
        ("F", "lubrificanti", "turno_semicontinuo", 72, 40),
    ],
    ids=[
        "day",
        "semicontinuous",
        "cycle",
        "fibre-semicontinuous",
        "abrasivi",
        "abrasivi-semicontinuous",
        "lub-day",
        "lub-semicontinuous",
        "lub-cycle",
        "lub-f-semicontinuous",
    ],
)
def test_the_permits_of_a_year(
    level: str, sector: str | None, role: str | None, reduction: int, former: int
) -> None:
    """Hours of reduction and of the ex festività by sector and shift."""
    roles = frozenset() if role is None else frozenset({role})
    result = month(9, level, sector, employment={"roles": roles})

    assert _yearly(result, LeaveBucket.ROL) == reduction
    assert _yearly(result, LeaveBucket.EX_FESTIVITA) == former


@pytest.mark.parametrize(
    ("level", "sector", "hired", "facts", "days"),
    [
        ("D1", None, date(2020, 1, 1), {}, 20),
        ("D1", None, date(2016, 1, 1), {}, 25),
        ("D1", "abrasivi", date(2016, 1, 1), {}, 25),
        ("D1", None, date(2000, 1, 1), {"category": _OFFICE}, 25),
        ("D", "lubrificanti", date(2020, 1, 1), {}, 20),
        ("D", "lubrificanti", date(2016, 1, 1), {}, 23),
        ("D", "lubrificanti", date(2008, 1, 1), {}, 27),
        ("F", "lubrificanti", date(2016, 1, 1), {}, 23),
        ("F", "lubrificanti", date(2008, 1, 1), {}, 27),
        ("A1", None, date(1990, 8, 31), {"category": WorkerCategory.QUADRO}, 27),
        ("D1", None, date(1990, 8, 31), {"category": _OFFICE}, 27),
        (
            "D1",
            None,
            date(1990, 8, 31),
            {"category": _MANUAL, "roles": frozenset({"qualifica_speciale"})},
            27,
        ),
        (
            "D1",
            None,
            date(1990, 8, 31),
            {"category": _MANUAL, "roles": frozenset()},
            25,
        ),
        ("D1", None, date(1990, 9, 1), {"category": _OFFICE}, 25),
    ],
    ids=[
        "four-weeks",
        "past-ten",
        "abrasivi-past-ten",
        "past-eighteen",
        "lub",
        "lub-past-ten",
        "lub-past-eighteen",
        "lub-f-past-ten",
        "lub-f-past-eighteen",
        "quadro-1990",
        "impiegato-1990",
        "qs-1990",
        "operaio-1990",
        "hired-in-september",
    ],
)
def test_the_ferie_of_a_year(
    level: str, sector: str | None, hired: date, facts: dict[str, object], days: int
) -> None:
    """Days on a week of five working days."""
    result = month(9, level, sector, hired=hired, employment=facts)

    assert _yearly(result, LeaveBucket.FERIE) == days


@pytest.mark.parametrize(
    ("number", "days", "hours"),
    [pytest.param(6, 20, 108, id="worked"), pytest.param(8, 0, 0, id="not-worked")],
)
def test_a_part_time_by_months_matures_in_its_months(
    number: int, days: int, hours: int
) -> None:
    """Art. 3 D 15 b) (p. 24): "riproporzionato"; work from January to June."""
    pattern = WorkPattern(months=frozenset(range(1, 7)))
    result = month(number, employment={"work_pattern": pattern})
    permits = (LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA)

    assert _yearly(result, LeaveBucket.FERIE) == days
    assert sum(_yearly(result, bucket) for bucket in permits) == hours


def _leaving(
    taken: int,
    *,
    level: str = "D1",
    sector: str | None = None,
    recover: bool | None = None,
    last: date = date(2026, 9, 30),
) -> PeriodResult:
    """End on ``last`` a worker hired in January, with ``taken`` days of ferie taken.

    Returns:
        The run of September: 15 days of ferie accrued, 51 and 30 hours.
    """
    opening = fresh_tax_year(
        2026,
        leave_balances=(
            LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(160), Decimal(12 * taken)),
            LeaveBalance(LeaveBucket.ROL, 2026, Decimal(544), Decimal(0)),
            LeaveBalance(LeaveBucket.EX_FESTIVITA, 2026, Decimal(320), Decimal(0)),
        ),
    )
    period = EmploymentPeriod(
        date(2026, 1, 1),
        last,
        TerminationCause.RESIGNATION,
        just_cause=False,
        recover_excess_ferie=recover,
    )
    return run(
        "regular",
        9,
        ccnl=CCNL,
        hired=date(2026, 1, 1),
        period=period,
        opening=opening,
        employment={"level_code": level, "roles": frozenset()},
        employer={"second_level_premium": True, "subsector": sector},
    )


def _paid(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.split("_2026")[0].removeprefix("leave_"): i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }


def test_the_leave_left_at_the_end() -> None:
    """Ten days: 1,106.40; 51 hours at 13.83006: 705.33; 30 hours: 414.90."""
    assert _paid(_leaving(5)) == {
        "ferie": Decimal("1106.40"),
        "rol": Decimal("705.33"),
        "ex_festivita": Decimal("414.90"),
    }


def test_the_day_of_the_abrasivi_is_eight_173ths() -> None:
    """Art. 16 (p. 72), 1/173 an hour: 2,166.50 x 8 / 173 x 10 = 1,001.85."""
    paid = _paid(_leaving(5, sector="abrasivi"))

    assert paid["ferie"] == Decimal("1001.85")


def test_the_day_of_a_quadro_has_the_ear() -> None:
    """The retribuzione globale of A1, 3,528.48: ten days are 1,613.02."""
    assert _paid(_leaving(5, level="A1"))["ferie"] == Decimal("1613.02")


@pytest.mark.parametrize(
    ("last", "days"),
    [(date(2026, 9, 15), "922.00"), (date(2026, 9, 16), "1106.40")],
    ids=["fifteen-days", "sixteen-days"],
)
def test_a_part_of_a_month_past_fifteen_days_is_whole(last: date, days: str) -> None:
    """Eight twelfths of 20 days less 5 are 8 1/3 days: 922.00; nine are 10."""
    assert _paid(_leaving(5, last=last))["ferie"] == Decimal(days)


def test_the_ferie_taken_in_excess_are_repaid() -> None:
    """Twenty days taken of fifteen: 5 x 110.6405 = 553.20 withheld."""
    assert _paid(_leaving(20, recover=True))["ferie"] == Decimal("-553.20")


@pytest.mark.parametrize(
    ("category", "allowance"),
    [(_OFFICE, "0"), (_MANUAL, "651.61")],
    ids=["impiegato", "operaio"],
)
def test_the_marriage_leave(category: WorkerCategory, allowance: str) -> None:
    """INPS owes an operaio 7 / 26 of 2,420.26, 651.61; the impiegato none."""
    days = tuple(date(2026, 9, day) for day in range(7, 24))
    event = DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE)
    result = month(9, events=(event,), employment={"category": category})
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_inps")]

    assert sum(paid, Decimal(0)) == Decimal(allowance)
