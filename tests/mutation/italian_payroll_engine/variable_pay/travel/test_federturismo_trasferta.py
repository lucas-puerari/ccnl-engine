"""Hand oracle: the Industria turistica trasferta, of the imprese di viaggi only.

Testo definitivo of 14 November 2016, art. 196 (Titolo XI, imprese di
viaggi e turismo e congressi): "un'indennità di trasferta pari al quindici
per cento di un ventiseiesimo della retribuzione mensile per ogni giornata
intera di assenza; per le assenze inferiori alle ventiquattro ore, ma
superiori alle sei ore, spetterà il dieci per cento"; habitual travel "in
ogni caso pari al dieci per cento"; abroad "venti per cento".  No other
comparto sets an allowance.  Level C1, March 2026 (tranche of the travel firms
of 1 September 2025): 1,755.32 a month, no seniority, no allowance.

- whole day: 1,755.32 x 15% / 26 = 263.298 / 26 = 10.1268 -> 10.13;
- 8 hours away: 1,755.32 x 10% / 26 = 175.532 / 26 = 6.7512 -> 6.75;
- 6 hours away: none;
- abroad: 1,755.32 x 20% / 26 = 351.064 / 26 = 13.5025 -> 13.50;
- habitual travel, whole, partial or abroad: 10% -> 6.75;
- a small agency, 1,740.86 (art. 203): 1,740.86 x 15% / 26 = 10.0434 -> 10.04.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

_DAY = date(2026, 3, 10)
_VIAGGI = "imprese_viaggi_turismo"


def _daily(
    subsector: str | None,
    hours: str = "24",
    *,
    abroad: bool = False,
    habitual: bool = False,
) -> object:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        hours_away=Decimal(hours),
        abroad=abroad,
        habitual_travel=habitual,
        tfr_base="none",
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50), subsector=subsector),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="industria-turistica-federturismo",
        level_code="C1",
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


@pytest.mark.census("industria-turistica-federturismo")
@pytest.mark.parametrize(
    ("hours", "abroad", "habitual", "daily"),
    [
        ("24", False, False, "10.13"),
        ("8", False, False, "6.75"),
        ("6", False, False, "0"),
        ("24", True, False, "13.50"),
        ("24", False, True, "6.75"),
        ("8", False, True, "6.75"),
        ("24", True, True, "6.75"),
    ],
    ids=[
        "whole-day",
        "partial-day",
        "six-hours",
        "abroad",
        "habitual",
        "habitual-partial",
        "habitual-abroad",
    ],
)
def test_the_imprese_di_viaggi_pay_a_share_of_the_daily_pay(
    hours: str, abroad: bool, habitual: bool, daily: str
) -> None:
    """15% of a 26th a whole day, 10% past six hours, 20% abroad, 10% habitual."""
    assert _daily(_VIAGGI, hours, abroad=abroad, habitual=habitual) == Decimal(daily)


def test_a_small_agency_pays_it_on_its_own_table() -> None:
    """The lower table of art. 203, the same share."""
    assert _daily("agenzie_viaggio_minori") == Decimal("10.04")


def test_another_comparto_pays_no_allowance() -> None:
    """A hotel refunds the costs only: art. 196 is of the imprese di viaggi."""
    assert _daily("strutture_alberghiere") == Decimal(0)


def test_an_unstated_subsector_is_rejected() -> None:
    """The allowance is of one comparto: the run needs the employer's."""
    with pytest.raises(MissingRuleError, match="some sub-sectors only"):
        _daily(None)
