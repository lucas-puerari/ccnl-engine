"""Hand oracle: the Industria turistica night, holiday and Sunday supplements.

Testo definitivo of 14 November 2016: the parte generale hands the night
and holiday rates to each comparto (artt. 81, 86).  Hotels (art. 174):
night 24-6 at 25%, 12% for the qualifica notturna; holidays at 20% (art.
176); imprese di viaggi: holidays at 40% (art. 194), no ordinary night
rate; pubblici esercizi: holidays at 20% (art. 265); every comparto: 10% of
the hourly paga base on a Sunday worked with the rest on another day (art.
85).  Level C1, March 2026 (tranche of 1 June 2025): 1,771.21 a month,
no seniority, no allowance, over the divisor 172 of art. 109; 8 hours:

- hotel night 25%: 1,771.21 x 8 x 0.25 / 172 = 3,542.42 / 172 = 20.5954 -> 20.60;
- qualifica notturna 12%: 1,771.21 x 8 x 0.12 / 172 = 1,700.3616 / 172
  = 9.8858 -> 9.89;
- viaggi, on their own table, 1,755.32 a month, holiday 40%: 32.6571 -> 32.66;
  Sunday 10%: 8.1643 -> 8.16; small agencies, 1,740.86: 32.3881 -> 32.39;
- small hotels, 1,761.55, and small campsites, 1,763.46: night 20.4831 -> 20.48
  and 20.5053 -> 20.51; holiday 16.3865 -> 16.39 and 16.4043 -> 16.40;
- pubblici esercizi holiday 20%: 1,771.21 x 8 x 0.20 / 172 = 2,833.936 / 172
  = 16.4764 -> 16.48;
- Sunday 10%: 1,771.21 x 8 x 0.10 / 172 = 1,416.968 / 172 = 8.2382 -> 8.24.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import HolidayWorkEvent, NightShiftEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.event_kinds import HolidayWorkKind

_HOURS = Decimal(8)


def _supplement(
    subsector: str | None,
    event: NightShiftEvent | HolidayWorkEvent,
    roles: frozenset[str] | None = frozenset(),
) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="industria-turistica-federturismo",
            level_code="C1",
            opening_state=PeriodState.zero(),
            events=(event,),
            roles=roles,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (amount,) = (
        d.amount for d in result.decisions if d.reason_code == "ccnl_supplement_applied"
    )
    assert amount is not None
    return amount


def _night() -> NightShiftEvent:
    return NightShiftEvent(date(2026, 3, 20), hours=_HOURS)


def _holiday(kind: HolidayWorkKind = HolidayWorkKind.HOLIDAY) -> HolidayWorkEvent:
    return HolidayWorkEvent(date(2026, 3, 19), hours=_HOURS, kind=kind)


@pytest.mark.census("industria-turistica-federturismo")
@pytest.mark.parametrize(
    ("subsector", "roles", "amount"),
    [
        ("strutture_alberghiere", frozenset(), "20.60"),
        ("strutture_alberghiere", frozenset({"qualifica_notturna"}), "9.89"),
        ("porti_turistici", frozenset(), "20.60"),
        ("pubblici_esercizi", frozenset(), "20.60"),
        ("aria_aperta", frozenset(), "20.60"),
        ("alberghi_minori", frozenset(), "20.48"),
        ("aria_aperta_minori", frozenset(), "20.51"),
    ],
    ids=[
        "hotel",
        "qualifica-notturna",
        "porti",
        "pubblici-esercizi",
        "aria-aperta",
        "alberghi-minori",
        "aria-aperta-minori",
    ],
)
def test_the_night_hours_of_a_comparto(
    subsector: str, roles: frozenset[str], amount: str
) -> None:
    """25% of the hourly pay from 24 to 6; 12% for the qualifica notturna."""
    assert _supplement(subsector, _night(), roles) == Decimal(amount)


@pytest.mark.census("industria-turistica-federturismo")
@pytest.mark.parametrize(
    ("subsector", "amount"),
    [
        ("strutture_alberghiere", "16.48"),
        ("imprese_viaggi_turismo", "32.66"),
        ("agenzie_viaggio_minori", "32.39"),
        ("alberghi_minori", "16.39"),
        ("aria_aperta_minori", "16.40"),
        ("stabilimenti_balneari", "16.48"),
        ("pubblici_esercizi", "16.48"),
        ("aria_aperta", "16.48"),
    ],
)
def test_the_holiday_hours_of_a_comparto(subsector: str, amount: str) -> None:
    """20% of the hourly pay on a festività; 40% in the imprese di viaggi."""
    assert _supplement(subsector, _holiday()) == Decimal(amount)


@pytest.mark.census("industria-turistica-federturismo")
@pytest.mark.parametrize(
    ("subsector", "amount"),
    [(None, "8.24"), ("imprese_viaggi_turismo", "8.16")],
    ids=["None", "imprese_viaggi_turismo"],
)
def test_the_sunday_allowance_is_of_every_comparto(
    subsector: str | None, amount: str
) -> None:
    """10% of the hourly paga base on a Sunday with the rest on another day."""
    assert _supplement(subsector, _holiday(HolidayWorkKind.SUNDAY)) == Decimal(amount)


def test_the_imprese_di_viaggi_set_no_ordinary_night_rate() -> None:
    """Art. 193 prices only the night overtime: the caller states the amount."""
    with pytest.raises(MissingRuleError, match="night supplement band"):
        _supplement("imprese_viaggi_turismo", _night())
