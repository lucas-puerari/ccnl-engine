"""Legno arredamento Federlegno art. 23: a holiday on a Sunday pays 1/26.

"Qualora una delle festività elencate ai punti b), c) e d) del primo comma
cada di domenica, ai lavoratori è dovuto, in aggiunta alla normale
retribuzione mensile, l'importo di una quota giornaliera pari a 1/26 della
normale retribuzione mensile" (CCNL 2010, p. 68).  4 October 2026 is a
Sunday and a holiday by law from 2026, which the list takes 'salvo
eventuali modifiche di legge': one quota.  1 November 2026 is a Sunday and
the day 4 November is celebrated: one quota, the 4 November being paid in
the reduction of hours (art. 21).
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.sunday_holiday.services import CAPABILITY
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.types import PeriodId

_CENT = Decimal("0.01")


@pytest.mark.census("legno-arredamento-federlegno")
@pytest.mark.parametrize(("month", "day"), [(10, "2026-10-04"), (11, "2026-11-01")])
def test_a_holiday_on_the_sunday_pays_a_twenty_sixth(month: int, day: str) -> None:
    """The quota is the monthly pay over 26, in a firm with its own premium."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(20), second_level_premium=True
            ),
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 27),
            ccnl_id="legno-arredamento-federlegno",
            level_code="AS1",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            sector=EmploymentSector.PRIVATE,
            weekly_rest_day=Weekday.SUNDAY,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    (decision,) = [d for d in result.decisions if d.capability == CAPABILITY]
    assert decision.amount is not None
    assert str(decision.inputs["days"]) == day
    monthly = result.period_gross - decision.amount
    assert decision.amount == (monthly / 26).quantize(_CENT, rounding=ROUND_HALF_UP)
