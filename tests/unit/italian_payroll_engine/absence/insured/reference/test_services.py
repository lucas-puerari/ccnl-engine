"""The contractual pay of 1 February and the month of a new table.

Round amounts of a level that rises on 1 June 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.reference.services import (
    february_pay,
    minimum_moved,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from tests.knowledge.italian_payroll_engine.employment.agri_builders import provincial

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.second_level.inputs import (
        SecondLevelElement,
    )
    from italian_payroll_engine.period.context.services import RunContext

D = Decimal
_JUNE = date(2026, 6, 1)


def _ctx(
    day: date,
    *elements: SecondLevelElement,
    since: int = 2024,
    increments: str = "0",
    seniority: SeniorityFact | None = None,
) -> RunContext:
    start = date(since, 1, 1)
    pay = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=start, valid_until=_JUNE, value=D(1300)),
            ValidityPeriod(valid_from=_JUNE, valid_until=None, value=D(1400)),
        )
        if since < 2026
        else (ValidityPeriod(valid_from=_JUNE, valid_until=None, value=D(1400)),)
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            cp=SimpleNamespace(year=day.year, month=day.month),
            full_time_chain=SimpleNamespace(seniority=D(increments)),
            contract=SimpleNamespace(
                level=SimpleNamespace(base_salary=pay),
                tctx=SimpleNamespace(competence=day),
                ccnl=load_ccnl("operai-agricoli-florovivaisti"),
            ),
            request=SimpleNamespace(
                level_code="Area2",
                seniority=seniority,
                employer=SimpleNamespace(second_level_elements=elements),
            ),
        ),
    )


@pytest.mark.parametrize(
    ("since", "pay"),
    [
        (None, D(1300)),
        (date(2026, 2, 1), D(1400)),
        (date(2026, 2, 2), None),
        (date(2026, 7, 1), None),
        (date(2026, 7, 2), D(1300)),
    ],
    ids=["no-element", "on-the-day", "a-day-late", "this-month", "still-to-come"],
)
def test_the_pay_of_the_first_of_february(
    since: date | None, pay: Decimal | None
) -> None:
    """The table and the province of that day, unknown for an element of later."""
    elements = () if since is None else (provincial("100", since),)
    assert february_pay(_ctx(date(2026, 7, 1), *elements)) == pay


def test_a_table_that_starts_later() -> None:
    """No minimo on 1 February."""
    assert february_pay(_ctx(date(2026, 7, 1), since=2026)) is None


@pytest.mark.parametrize(
    ("month", "recognised", "paid", "pay"),
    [
        (7, date(2020, 1, 1), "30", D(1330)),
        (7, date(2020, 2, 1), "30", D(1330)),
        (7, date(2020, 2, 2), "30", D(1320)),
        (7, date(2020, 7, 1), "30", D(1320)),
        (7, date(2024, 7, 1), "10", D(1300)),
        (7, date(2026, 5, 1), "0", D(1300)),
        (7, date(2010, 7, 1), "50", D(1350)),
        (1, date(2020, 2, 1), "20", D(1320)),
        (7, date(2026, 5, 1), "10", D(1300)),
    ],
    ids=[
        "three-steps",
        "on-the-day",
        "a-day-late",
        "matured-in-july",
        "the-first-in-july",
        "hired-in-may",
        "the-most",
        "january",
        "stated-apart",
    ],
)
def test_the_increments_of_the_first_of_february(
    month: int, recognised: date, paid: str, pay: Decimal
) -> None:
    """10 euro a step every 24 months: those matured since are left out."""
    fact = SeniorityFact.since(recognised, SenioritySource.EMPLOYER_RECORDS)
    ctx = _ctx(date(2026, month, 1), increments=paid, seniority=fact)
    assert february_pay(ctx) == pay


def test_increments_without_a_seniority() -> None:
    """Nothing says which were there on 1 February."""
    assert february_pay(_ctx(date(2026, 7, 1), increments="30")) == D(1300)


@pytest.mark.parametrize(
    ("day", "since", "moved"),
    [
        (date(2026, 5, 31), 2024, False),
        (date(2026, 6, 1), 2024, True),
        (date(2026, 6, 30), 2024, True),
        (date(2026, 7, 1), 2024, False),
        (date(2026, 6, 30), 2026, False),
    ],
)
def test_the_month_of_a_new_table(day: date, since: int, *, moved: bool) -> None:
    """June alone; without a table before there is nothing to compare."""
    assert minimum_moved(_ctx(day, since=since)) is moved
