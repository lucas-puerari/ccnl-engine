"""Boundaries of the optional rolling June-May equalisation reference."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.equalisation.reference.rules import (
    reference_window,
)
from italian_payroll_engine.compensation.equalisation.rules import (
    _second_level,
    equalisation_outcome,
)
from italian_payroll_engine.compensation.equalisation.share.rules import served
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.equalisation.models import (
        EqualisationElement,
    )
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_CCNL = load_ccnl("studi-professionali-confprofessioni")
_ELEMENT = cast("EqualisationElement", _CCNL.parameters.equalisation_element)


def _request(
    start: date, end: date | None = None, month: int = 6, year: int = 2029
) -> PeriodCalculationRequest:
    """Set all EEG facts without altering any other contract.

    Returns:
        A request with June 2029 or May termination facts.
    """
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            prior_year=PriorYearTaxFacts(),
            period_id=PeriodId(year, month),
            level_code="3",
            employment_period=EmploymentPeriod(start, end),
            individual_elements=(),
            weekly_hours=WeeklyHours(Decimal(40)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            employer=SimpleNamespace(
                second_level_premium=False, second_level_elements=()
            ),
        ),
    )


@pytest.mark.parametrize(
    ("start", "share"),
    [
        (date(2028, 6, 16), Decimal(1)),
        (date(2028, 6, 17), Decimal(11) / 12),
        (date(2029, 5, 17), Decimal(1) / 12),
        (date(2029, 5, 18), Decimal(0)),
        (date(2029, 6, 1), Decimal(0)),
    ],
)
def test_fourteen_fifteen_and_may_june(start: date, share: Decimal) -> None:
    """June 16 and May 17 yield 15 days; June 17 and May 18 yield 14."""
    assert served(_ELEMENT, _request(start)) == share


def test_next_reference_year_and_exact_day_cutoffs() -> None:
    """The June 2028 leaver earns 1/12 of 90 at day 15, zero at day 14."""
    for year, month, day, expected in (
        (2028, 6, 14, ()),
        (2028, 6, 15, (Decimal("7.50"),)),
        (2028, 10, 31, (Decimal("37.50"),)),
        (2029, 6, 1, ()),
        (2029, 6, 14, ()),
        (2029, 6, 15, (Decimal("7.50"),)),
        (2029, 12, 31, (Decimal("52.50"),)),
    ):
        end = date(year, month, day)
        req = _request(date(2028, 6, 1), end, month, year)
        outcome = equalisation_outcome(req, _CCNL, RunKind.TERMINATION)
        assert tuple(e.amount for e in outcome.events) == expected


def test_june_run_then_termination_keeps_reference_windows_apart() -> None:
    """June 2029 regular pays 90; departure on June 15 adds only 7.50."""
    req = _request(date(2028, 6, 1), date(2029, 6, 15))
    assert reference_window(_ELEMENT, req, RunKind.REGULAR) == (
        date(2028, 6, 1),
        date(2029, 5, 31),
        2029,
    )
    assert reference_window(_ELEMENT, req, RunKind.TERMINATION) == (
        date(2029, 6, 1),
        date(2029, 6, 15),
        2030,
    )
    assert [
        e.amount for e in equalisation_outcome(req, _CCNL, RunKind.REGULAR).events
    ] == [Decimal(90)]
    assert [
        e.amount for e in equalisation_outcome(req, _CCNL, RunKind.TERMINATION).events
    ] == [Decimal("7.50")]


def test_termination_in_the_reference_period() -> None:
    """May 14 yields 11/12 of EUR 90 = 82.50; May 15 yields EUR 90.

    Art. 3 bis c. 5 explicitly includes workers who cease during the reference
    period but c. 3 names June for payment and does not specify when a former
    worker receives it. Reading: settle it at departure, up to EUR 100 at
    levels Q-2 before June, rather than omit their accrued entitlement.
    """
    for end, expected in (
        (date(2029, 5, 14), Decimal("82.50")),
        (date(2029, 5, 15), Decimal("90.00")),
    ):
        req = _request(date(2028, 6, 1), end, month=5)
        outcome = equalisation_outcome(req, _CCNL, RunKind.TERMINATION)
        assert [event.amount for event in outcome.events] == [expected]


def _with_second_level(hired: date | None) -> PeriodCalculationRequest:
    """Return June 2029 with EUR 5 a month of second-level pay at level 3.

    Returns:
        The request, without the employment period when ``hired`` is ``None``.
    """
    pay = SimpleNamespace(
        monthly=Decimal(5), applies_to=lambda level, _day: level == "3"
    )
    employer = SimpleNamespace(second_level_premium=True, second_level_elements=(pay,))
    facts = vars(_request(hired or date(2020, 1, 1))) | {"employer": employer}
    if hired is None:
        facts["employment_period"] = None
    return cast("PeriodCalculationRequest", SimpleNamespace(**facts))


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        pytest.param(date(2020, 1, 1), "30.00", id="a-whole-year"),
        pytest.param(date(2028, 12, 1), "15.00", id="hired-in-december"),
    ],
)
def test_the_second_level_pay_of_the_months_comes_off(hired: date, paid: str) -> None:
    """EUR 5 a month off 90: 90 - 60 for a year, 45 - 30 for six months."""
    outcome = equalisation_outcome(_with_second_level(hired), _CCNL, RunKind.REGULAR)
    assert [e.amount for e in outcome.events] == [Decimal(paid)]


def test_without_the_dates_the_second_level_counts_the_whole_year() -> None:
    """Twelve months of EUR 5."""
    request = _with_second_level(None)
    assert _second_level(_ELEMENT, request, RunKind.REGULAR) == Decimal(60)
