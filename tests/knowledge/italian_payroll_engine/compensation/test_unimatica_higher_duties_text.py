"""Informatica PMI (Unimatica): the duties of a higher level done for a time.

CCNL signed on 9 July 2018, art. 37 (p. 72 of the CNEL deposit, sha256
10335cae1af0...): "Al lavoratore che sia adibito non occasionalmente e con
carattere di prevalenza a mansioni di livello superiore al suo, dovrà essere
corrisposto un compenso di importo pari alla differenza fra la retribuzione
di fatto percepita e quella minima del predetto livello superiore; comunque,
trascorso un periodo di cinque mesi continuativi [...] il lavoratore
acquisisce il passaggio al livello superiore".  Who stands in for a worker
absent with the right to the job has the sum "senza che ne derivi il
passaggio di livello"; periods added up give the level "quando la somma di
tali periodi sia superiore a sei mesi nell'arco di nove mesi".

March 2026: level 6 is 1941.05, level 5 is 2065.18, level 4 is 2185.72 (minimo,
contingenza, EDR); three increments at level 6 are 39.51.  From the 10th to
the 20th are 9 of the 22 weekdays: (2065.18 - 1941.05 - 39.51) x 9 / 22 =
84.62 x 9 / 22 = 34.62.

READING, what the sum enters: it is ordinary pay of the days of the duties
("quanto compete al lavoratore quale corrispettivo in via ordinaria", art.
115 of the printed edition), so four hours of overtime in them are paid
(1980.56 + 84.62) / 169 x 1.31 x 4 = 64.03, and out of them 61.41; five sick
days are priced on the pay with it; the thirteenth, the "normale retribuzione
mensile percepita" (art. 80), holds it whole when the period is running on
the day of the payment and not at all once it has ended.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HigherDuties,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_NONE = SeniorityFact(0, date(2026, 3, 1), SenioritySource.PAYSLIP)
_THREE = SeniorityFact(75, date(2026, 3, 1), SenioritySource.PAYSLIP)
_MARCH = (HigherDuties("5", date(2026, 3, 10), date(2026, 3, 20)),)


def _run(month: int = 3, **facts: object) -> PeriodResult:
    request = {
        "employer": EmployerProfile(headcount=Headcount(20)),
        "period_id": PeriodId(year=2026, month=month),
        "payment_date": date(2026, month, 18),
        "ccnl_id": "informatica-pmi-unimatica",
        "level_code": "6",
        "category": WorkerCategory.IMPIEGATO,
        "opening_state": PeriodState.zero(),
        "employment_period": EmploymentPeriod(date(2025, 1, 1)),
        "roles": frozenset(),
        "seniority": _THREE,
        **facts,
    }
    return calculate_period(
        PeriodCalculationRequest(**request),  # type: ignore[arg-type]
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _paid(result: PeriodResult, name: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if name in i.item_id), Decimal(0))


def _duties(result: PeriodResult) -> Decimal:
    return _paid(result, "HIGHER_DUTIES")


_PART_TIME: dict[str, Any] = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}
_EXTRA = IndividualElement("superminimo", Decimal(200))


@pytest.mark.parametrize(
    ("facts", "owed"),
    [
        pytest.param({"seniority": _THREE}, "34.62", id="three-increments"),
        # (2065.18 - 1941.05) x 9 / 22
        pytest.param({"seniority": _NONE}, "50.78", id="no-increments"),
        # (2065.18 x 20 / 40 - 970.53 - 19.76) x 9 / 22
        pytest.param({"seniority": _THREE, **_PART_TIME}, "17.30", id="half-time"),
        # 200.00 is above the gap of 124.13: the pay in fact has the minimum.
        pytest.param(
            {"seniority": _NONE, "individual_elements": (_EXTRA,)},
            "0",
            id="superminimo",
        ),
    ],
)
def test_the_difference_from_the_pay_of_the_worker(
    facts: dict[str, Any], owed: str
) -> None:
    """The higher minimum less the pay in fact, on the days of the duties."""
    own, result = _run(**facts), _run(higher_duties=_MARCH, **facts)

    assert _duties(own) == 0
    assert _duties(result) == Decimal(owed)
    for name in ("base_salary", "seniority"):
        assert _paid(result, name) == _paid(own, name)


def test_a_promotion_and_duties_in_one_month() -> None:
    """The promotion pays level 5 with its increments, the duties of level 4 the rest.

    Level 5 from the 18th.  The duties of level 4 pay six weekdays at level
    6, (2185.72 - 1980.56) x 6 / 22 = 55.95, and three at level 5, (2185.72 -
    2065.18 - 40.30) x 3 / 22 = 10.94.
    """
    result = _run(
        level_code="5",
        month_segments=(
            MonthSegment(date(2026, 3, 1), "6"),
            MonthSegment(date(2026, 3, 18), "5"),
        ),
        higher_duties=(HigherDuties("4", date(2026, 3, 10), date(2026, 3, 20)),),
    )

    # 1941.05 x 12 / 22 + 2065.18 x 10 / 22
    assert _paid(result, "base_salary") == Decimal("1997.48")
    assert _duties(result) == Decimal("66.89")


def test_the_overtime_of_the_period() -> None:
    """The hour holds the sum on a day of the duties, not on another one."""

    def paid(day: int) -> Decimal:
        event = OvertimeEvent(date(2026, 3, day), Decimal(4), kind=OvertimeKind.WEEKDAY)
        return _paid(_run(events=(event,), higher_duties=_MARCH), "evt0")

    assert (paid(12), paid(25)) == (Decimal("64.03"), Decimal("61.41"))


def test_the_sick_days_of_the_period() -> None:
    """Five sick days are off at 3/13 of 2065.18, and topped up to the same."""
    sick = SicknessEpisode("a", date(2026, 3, 12), date(2026, 3, 18))
    result = _run(events=(sick,), higher_duties=_MARCH)

    assert _paid(result, "evt0_abs") == Decimal("476.58")
    assert _paid(result, "evt0_intg") + _paid(result, "evt0_crnz") == Decimal("476.58")


@pytest.mark.parametrize(
    ("ended", "owed"),
    [(None, "84.62"), (date(2026, 12, 10), "0")],
    ids=["running-when-paid", "ended-before"],
)
def test_the_thirteenth(ended: date | None, owed: str) -> None:
    """It is the pay in force on the day it is paid."""
    result = _run(
        12,
        run=PayrollRun(RunKind.THIRTEENTH, 12, 2026),
        seniority=SeniorityFact(75, date(2026, 12, 1), SenioritySource.PAYSLIP),
        higher_duties=(HigherDuties("5", date(2026, 11, 2), ended),),
    )

    assert _duties(result) == Decimal(owed)


def _notices(*periods: HigherDuties, month: int = 3) -> list[str]:
    result = _run(month, higher_duties=periods, seniority=_NONE)
    found = [i for i in result.issues if i.code == "higher_duties_passage_reached"]
    assert not any(i.blocks for i in found)
    return [i.message for i in found]


@pytest.mark.parametrize(
    ("started", "absent", "reached"),
    [
        pytest.param(date(2025, 11, 1), None, True, id="five-months-on-31-march"),
        pytest.param(date(2025, 11, 2), None, False, id="a-day-short"),
        pytest.param(date(2025, 11, 1), True, False, id="for-one-absent"),
    ],
)
def test_five_months_in_a_row_give_the_level(
    started: date, absent: bool | None, *, reached: bool
) -> None:
    """The run says so and names the level to state."""
    found = _notices(HigherDuties("5", started, replaces_absent=absent))

    assert bool(found) is reached
    assert all("state level 5 from that day" in message for message in found)


def test_more_than_six_months_in_nine_give_the_level() -> None:
    """184 days from July 2025 to March 2026 are six months, 185 are more."""
    first = HigherDuties("5", date(2025, 7, 1), date(2025, 10, 31))

    # 123 days, then 61 and 62.
    assert not _notices(first, HigherDuties("5", date(2026, 1, 30), date(2026, 3, 31)))
    last = HigherDuties("5", date(2026, 1, 29), date(2026, 3, 31))
    assert _notices(first, last)
    # A period that ended before the nine months counts for nothing.
    old = HigherDuties("5", date(2025, 3, 1), date(2025, 6, 30))
    assert _notices(old, first, last) == _notices(first, last)


@pytest.mark.parametrize(
    ("ccnl", "level", "duties", "words"),
    [
        ("informatica-pmi-unimatica", "6", "7", "not above level 6"),
        ("informatica-pmi-unimatica", "6", "6", "not above level 6"),
        ("metalmeccanico-federmeccanica", "C2", "C3", "EmploymentChange.level_code"),
    ],
    ids=["lower", "same", "no-clause"],
)
def test_duties_that_cannot_be_paid(
    ccnl: str, level: str, duties: str, words: str
) -> None:
    """The refusal says what to state instead."""
    with pytest.raises(InvalidInputError, match=words) as raised:
        _run(
            ccnl_id=ccnl,
            level_code=level,
            higher_duties=(HigherDuties(duties, date(2026, 3, 10)),),
        )
    assert raised.value.field == "Employment.higher_duties"
