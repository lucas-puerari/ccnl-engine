"""The contractual pay of 1 February and the month of a new table, Area 2.

Florovivaisti: 8.09101 an hour in February 2026, 8.50259 from 1 June, x 169.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.absence.insured.reference.services import february_pay, minimum_moved
from ccnl_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from tests.knowledge.ccnl_engine.employment.agri_builders import provincial

if TYPE_CHECKING:
    from ccnl_engine.compensation.second_level.inputs import SecondLevelElement
    from ccnl_engine.period.context.services import RunContext

D = Decimal
_JUNE = date(2026, 6, 1)


def _ctx(day: date, *elements: SecondLevelElement, since: int = 2024) -> RunContext:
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
            cp=SimpleNamespace(year=day.year),
            contract=SimpleNamespace(
                level=SimpleNamespace(base_salary=pay),
                tctx=SimpleNamespace(competence=day),
            ),
            request=SimpleNamespace(
                level_code="Area2",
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
