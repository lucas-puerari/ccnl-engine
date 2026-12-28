"""The months each average of the commissions counts, by hand."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.balance.competence.month.models import ClosedMonth
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.run.models import PayrollRun
from ccnl_engine.variable_pay.commission.history.rules import (
    averaged_months,
    closed_average,
    unknown_months,
)

if TYPE_CHECKING:
    from ccnl_engine.period.requests import PeriodCalculationRequest

_TWELVE, _HALF, _YEAR = "twelve_month_average", "half_year_average", "year_average"


def _request(
    run: PayrollRun | None,
    month: int,
    closed: dict[date, str | None] | None = None,
    hired: date | None = None,
) -> PeriodCalculationRequest:
    state = PeriodState.zero()
    months = tuple(
        ClosedMonth(m, commissions=None if v is None else Decimal(v))
        for m, v in (closed or {}).items()
    )
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            run=run,
            period_id=SimpleNamespace(year=2026, month=month),
            opening_state=replace(
                state, accrual=replace(state.accrual, closed_months=months)
            ),
            employment_period=None if hired is None else EmploymentPeriod(hired),
        ),
    )


@pytest.mark.parametrize(
    ("name", "month", "first", "last", "count"),
    [
        (_TWELVE, 1, date(2025, 1, 1), date(2025, 12, 1), 12),
        (_TWELVE, 6, date(2025, 6, 1), date(2026, 5, 1), 12),
        (_HALF, 1, date(2025, 7, 1), date(2025, 12, 1), 6),
        (_HALF, 6, date(2025, 7, 1), date(2025, 12, 1), 6),
        (_HALF, 7, date(2026, 1, 1), date(2026, 6, 1), 6),
        (_HALF, 12, date(2026, 1, 1), date(2026, 6, 1), 6),
    ],
)
def test_the_months_of_each_window(
    name: str, month: int, first: date, last: date, count: int
) -> None:
    """Twelve months before the run, or the calendar half-year that ended."""
    months = averaged_months(_request(None, month), name)
    assert (months[0], months[-1], len(months)) == (first, last, count)


def test_the_year_belongs_to_a_tredicesima_run() -> None:
    """January to November, December too once closed; none for another run."""
    december = PayrollRun.thirteenth(2026, 12)
    months = averaged_months(_request(december, 12), _YEAR)
    assert (months[0], months[-1]) == (date(2026, 1, 1), date(2026, 11, 1))
    closed: dict[date, str | None] = {date(2026, 12, 1): "1"}
    assert averaged_months(_request(december, 12, closed), _YEAR)[-1].month == 12
    for run in (None, PayrollRun.regular(2026, 12)):
        assert averaged_months(_request(run, 12), _YEAR) == ()
    assert averaged_months(_request(december, 12), "notice_average") == ()


@pytest.mark.parametrize(
    ("hired", "first"), [(date(2026, 2, 1), 2), (date(2026, 2, 2), 3)]
)
def test_the_service_counts_from_its_first_whole_month(hired: date, first: int) -> None:
    """Hired on the first day February counts, on the second March does."""
    months = averaged_months(_request(None, 6, hired=hired), _TWELVE)
    assert [m.month for m in months] == list(range(first, 6))


def test_the_average_is_to_the_cent_and_only_of_known_months() -> None:
    """(100 + 0 + 100) / 3 = 66.67; an unknown month gives none."""
    april, may, march = (date(2026, m, 1) for m in (4, 5, 3))
    hired = date(2026, 3, 1)
    known = _request(None, 6, {march: "100", april: "0", may: "100"}, hired)
    assert closed_average(known, _TWELVE) == Decimal("66.67")
    assert unknown_months(known, _TWELVE) == ()
    unknown = _request(None, 6, {march: "100", april: None, may: "100"}, hired)
    assert closed_average(unknown, _TWELVE) is None
    assert unknown_months(unknown, _TWELVE) == (april,)
    first = _request(None, 6, {march: "100"}, hired)
    assert unknown_months(first, _TWELVE) == (april, may)
    empty = _request(None, 6, {}, hired)
    assert closed_average(empty, _TWELVE) is None
    assert unknown_months(empty, _TWELVE) == ()
    assert closed_average(_request(None, 3, {}, hired), _TWELVE) is None
