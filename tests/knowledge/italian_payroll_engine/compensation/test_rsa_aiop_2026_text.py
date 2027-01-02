"""RSA AIOP: the CCNL of 10 December 2026 and the premio di anzianità.

CCNL, PDF p. 36 (art. 54), table "al 1/1/27": H 3,558.25, C 1,533.38,
A 1,321.46.  Art. 43 (p. 30): 90% of the normal pay for days 1 to 17 of a
sickness; level C 1,419.80 / 26 (art. 56) = 54.6077 a day, so 3 x 90% =
147.44 and 6 x 90% = 294.89.  Art. 58 (p. 38): 17.00 for 12 hours of pronta
disponibilità, a shorter turn pro rata "maggiorata del 10%", 6 hours 9.35.
Art. 60 (p. 39): 17.82 a holiday turn beyond half its hours, 8.91 up to
half; reperibilità with residence 79.47 a month, or 6.16 a day.
Accordo ponte of 3 October 2023 (PDF p. 5, "Premio di anzianità"): 40.00 to
levels A to E3 with ten years at signing.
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
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    StandbyEvent,
    StandbyKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    WorkerCategory,
)
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("rsa-aiop")

_ENGINE = PayrollEngine.bundled()


def _run(
    *events: WorkEvent,
    month: int = 12,
    year: int = 2026,
    level: str = "C",
    hired: date = date(2025, 1, 1),
) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="rsa-aiop",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                seniority=new_hire(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="A005", events=events),
        )
    )


@pytest.mark.parametrize(
    ("level", "amount"),
    [("A", "1321.46"), ("C", "1533.38"), ("H", "3558.25")],
)
def test_the_table_of_january_2027(level: str, amount: str) -> None:
    """The minimum of art. 54."""
    result = _run(month=1, year=2027, level=level)

    assert amounts(result, "base_salary") == [Decimal(amount)]


def test_the_first_days_of_a_sickness() -> None:
    """Nine working days from 14 December: three of carenza and six more."""
    result = _run(sickness_episode("s", date(2026, 12, 14), date(2026, 12, 23)))
    paid = {
        item.item_id.rsplit("_", 1)[-1]: item.amount
        for item in result.pay_items
        if item.item_id.endswith(("_crnz", "_inps", "_intg"))
    }

    assert paid["crnz"] == Decimal("147.44")
    # the INPS indemnity and the top-up reach 90% together
    assert paid["inps"] + paid["intg"] == Decimal("294.89")


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        (
            StandbyEvent(date(2026, 12, 20), StandbyKind.HOURS, Decimal(12)),
            "17.00",
        ),
        (StandbyEvent(date(2026, 12, 11), StandbyKind.HOURS, Decimal(6)), "9.35"),
        (
            StandbyEvent(date(2026, 12, 1), StandbyKind.RESIDENTIAL_MONTH, Decimal(1)),
            "79.47",
        ),
        (
            StandbyEvent(date(2026, 12, 1), StandbyKind.RESIDENTIAL_DAY, Decimal(4)),
            "24.64",
        ),
        (
            HolidayWorkEvent(date(2026, 12, 25), shifts=1, service="over_half_shift"),
            "17.82",
        ),
        (
            HolidayWorkEvent(date(2026, 12, 26), shifts=1, service="half_shift"),
            "8.91",
        ),
    ],
    ids=[
        "pronta-12-hours",
        "pronta-6-hours",
        "residential-month",
        "residential-days",
        "holiday-long",
        "holiday-short",
    ],
)
def test_the_allowances_of_the_turns(event: WorkEvent, amount: str) -> None:
    """The fixed amounts of arts. 58 and 60."""
    assert amounts(_run(event), "2026-12-regular_evt0") == [Decimal(amount)]


@pytest.mark.parametrize(
    ("hired", "paid"),
    [(date(2013, 10, 3), ["40.00"]), (date(2013, 10, 4), [])],
    ids=["ten-years-at-signing", "one-day-short"],
)
def test_the_seniority_premium(hired: date, paid: list[str]) -> None:
    """Ten years at the company on 3 October 2023."""
    result = _run(level="D2", month=10, hired=hired)

    assert amounts(result, "allowance_PREMIO_ANZIANITA_2023") == [
        Decimal(x) for x in paid
    ]
