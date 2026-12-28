"""Boundaries of the optional rolling June-May equalisation reference."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.equalisation.rules import equalisation_outcome
from ccnl_engine.compensation.equalisation.share import served
from ccnl_engine.inputs import EmploymentPeriod, WeeklyHours
from ccnl_engine.irpef.declaration.inputs import PriorYearTaxFacts
from ccnl_engine.run.models import RunKind
from ccnl_engine.run.types import PeriodId

if TYPE_CHECKING:
    from ccnl_engine.compensation.equalisation.models import EqualisationElement
    from ccnl_engine.period.requests import PeriodCalculationRequest

_CCNL = load_ccnl("studi-professionali-confprofessioni")
_ELEMENT = cast("EqualisationElement", _CCNL.parameters.equalisation_element)


def _request(
    start: date, end: date | None = None, month: int = 6
) -> PeriodCalculationRequest:
    """Set all EEG facts without altering any other contract.

    Returns:
        A request with June 2029 or May termination facts.
    """
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            prior_year=PriorYearTaxFacts(),
            period_id=PeriodId(2029, month),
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
