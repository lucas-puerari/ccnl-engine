"""Studi art. 3 bis, pp. 1-2: annual EEG, June 2029 onward.

The first reference year is June 2028 to May 2029. A fraction of at least
15 days counts as a month. The agreement says 'assunti o cessati nel corso
del periodo', but does not state when a leaver before June is actually paid.
Declared reading: settle the accrued twelfths on termination, not in a
later run that cannot exist. A level 3 worker leaving 31 May 2029 after
starting 1 July 2028 has 11/12 * EUR 90 = EUR 82.50.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.equalisation.rules import equalisation_outcome
from ccnl_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from ccnl_engine.inputs import EmploymentPeriod, WeeklyHours
from ccnl_engine.irpef.declaration.inputs import PriorYearTaxFacts
from ccnl_engine.run.models import RunKind
from ccnl_engine.run.types import PeriodId

if TYPE_CHECKING:
    from ccnl_engine.period.requests import PeriodCalculationRequest

_CCNL = load_ccnl("studi-professionali-confprofessioni")


def _amount(
    year: int,
    month: int,
    *,
    hired: date = date(2028, 6, 1),
    ended: date | None = None,
    kind: RunKind = RunKind.REGULAR,
    level: str = "3",
    half: bool = False,
    treatment: Decimal | None = None,
) -> Decimal:
    """Return the EEG payable on a June regular or pre-June termination run.

    Returns:
        The gross EEG in EUR, zero when not owed.
    """
    elements = (
        ()
        if treatment is None
        else (
            SecondLevelElement(
                code="company_bonus",
                monthly=treatment,
                agreement=SecondLevelAgreement.COMPANY,
                valid_from=date(2028, 6, 1),
            ),
        )
    )
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            prior_year=PriorYearTaxFacts(),
            period_id=PeriodId(year, month),
            level_code=level,
            employment_period=EmploymentPeriod(hired, ended),
            individual_elements=(),
            weekly_hours=WeeklyHours(Decimal(20)) if half else None,
            full_time_weekly_hours=WeeklyHours(Decimal(40)) if half else None,
            employer=SimpleNamespace(
                second_level_premium=False,
                second_level_elements=elements,
            ),
        ),
    )
    result = equalisation_outcome(request, _CCNL, kind)
    return sum((event.amount for event in result.events), Decimal(0))


@pytest.mark.census("studi-professionali-confprofessioni")
def test_first_june_and_the_old_date() -> None:
    """Before June 2029 EUR 0; then level Q 100, level 3 90, level 5 80."""
    assert _amount(2028, 6) == 0
    assert _amount(2029, 5) == 0
    assert [_amount(2029, 6, level=level) for level in ("Q", "3", "5")] == [
        Decimal(100),
        Decimal(90),
        Decimal(80),
    ]


@pytest.mark.census("studi-professionali-confprofessioni")
def test_part_time_leaver_and_treatment() -> None:
    """Half of 90 is 45; leaver 11/12 is 82.50; 12*5 offsets 60 of 90."""
    assert _amount(2029, 6, half=True) == Decimal(45)
    assert _amount(
        2029,
        5,
        hired=date(2028, 7, 1),
        ended=date(2029, 5, 31),
        kind=RunKind.TERMINATION,
    ) == Decimal("82.50")
    assert _amount(2029, 6, treatment=Decimal(5)) == Decimal(30)
