"""Studi art. 3 bis, pp. 1-2: annual EEG, June 2029 onward.

The first reference year is June 2028 to May 2029. A fraction of at least
15 days counts as a month. The agreement says 'assunti o cessati nel corso
del periodo', but does not state when a leaver before June is actually paid.
Declared reading: settle the accrued twelfths on termination, not in a
later run that cannot exist. A level 3 worker leaving 31 May 2029 after
starting 1 July 2028 has 11/12 * EUR 90 = EUR 82.50.
The 1 June 2028 through 31 October 2028 leaver gets 5/12 * 90 =
EUR 37.50 on termination, even though regular payment begins in 2029.
A leaver on 31 December 2029 earns June-December 7/12 * 90 = EUR 52.50.
The regular June 2029 EUR 90 covers June 2028-May 2029 only; a June
2029 termination adds June 2029 (15 days or more), EUR 7.50, not EUR 90.
Art. 3 bis c. 5 on p. 2 says "assunti o cessati nel corso del periodo è
riproporzionato in dodicesimi" and "frazioni pari o superiori a 15 giorni".
Paying at termination remains a declared reading, not a printed date.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.equalisation.rules import equalisation_outcome
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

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
    """Return the EEG payable on a June regular or termination run.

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
def test_post_june_termination_uses_next_payment_year() -> None:
    """A 2028 leaver receives 5/12 * 90; a 2029 leaver 7/12 * 90."""
    assert _amount(
        2028, 10, ended=date(2028, 10, 31), kind=RunKind.TERMINATION
    ) == Decimal("37.50")
    assert _amount(
        2029, 12, ended=date(2029, 12, 31), kind=RunKind.TERMINATION
    ) == Decimal("52.50")
    assert _amount(
        2029, 5, ended=date(2029, 5, 31), kind=RunKind.TERMINATION
    ) == Decimal(90)
    assert _amount(2029, 6, ended=date(2029, 6, 1), kind=RunKind.TERMINATION) == 0
    assert _amount(2029, 6, ended=date(2029, 6, 14), kind=RunKind.TERMINATION) == 0
    assert _amount(
        2029, 6, ended=date(2029, 6, 15), kind=RunKind.TERMINATION
    ) == Decimal("7.50")
    assert _amount(2029, 6) == Decimal(90)
    assert _amount(
        2029, 6, ended=date(2029, 6, 15), kind=RunKind.TERMINATION
    ) == Decimal("7.50")
    assert _amount(
        2029,
        12,
        ended=date(2029, 12, 31),
        kind=RunKind.TERMINATION,
        treatment=Decimal(5),
    ) == Decimal("17.50")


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
