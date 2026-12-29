"""Hand oracle: rest-day work of the Vigilanza ASSIV servizi fiduciari.

CCNL 8 April 2013, ADAPT copy (sha256 c6b3a617...), Sezione Servizi
Fiduciari art. 14 (PDF p. 113): "un compenso pari al 10% della quota
giornaliera della normale retribuzione", 15% "Qualora il recupero di cui
sopra avvenga dopo sette giorni consecutivi di effettivo lavoro"; art. 23
(p. 116) the normale retribuzione is the paga conglobata and the scatti;
art. 10 (p. 111) the daily quota over 26, or 22 on a five-day week.

March 2026, level D, paga conglobata 1262.86 (from 1 December 2025):
- no scatti, over 26: 48.57154, 10% = 4.86, 15% = 7.29;
- one scatto of 15.00 (art. 25), 1277.86 over 26: 10% = 4.91, 15% = 7.37;
- five-day week, 1262.86 over 22: 57.40273, 10% = 5.74, 15% = 8.61.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import HolidayWorkEvent, HolidayWorkKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_SF = "vigilanza-privata-assiv-sf"
_DAY = date(2026, 3, 15)


def _rest_day(service: str | None) -> HolidayWorkEvent:
    return HolidayWorkEvent(
        _DAY, hours=Decimal(8), kind=HolidayWorkKind.REST_DAY, service=service
    )


def _run(
    event: HolidayWorkEvent,
    *,
    ccnl: str = _SF,
    level: str = "D",
    days: int | None = None,
    seniority: SeniorityFact | None = None,
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl,
            level_code=level,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(event,),
            full_time_week_days=days,
            seniority=seniority,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _decision(result: PeriodResult) -> CalculationDecision:
    (decision,) = (
        d for d in result.decisions if d.reason_code == "ccnl_supplement_applied"
    )
    return decision


@pytest.mark.census("vigilanza-privata-assiv-sf")
@pytest.mark.parametrize(
    ("service", "band", "amount"),
    [
        ("recovered", "SF_RIPOSO_SETTIMANALE", "4.86"),
        ("recovered_after_seven_days", "SF_RIPOSO_SETTIMANALE_OLTRE_7", "7.29"),
    ],
)
def test_one_rest_day_worked(service: str, band: str, amount: str) -> None:
    """1262.86 / 26 x 10% = 4.86; x 15% = 7.29; final, hours not apart."""
    decision = _decision(_run(_rest_day(service)))

    assert (
        decision.inputs["band_code"],
        decision.inputs["per_day"],
        decision.inputs["hours"],
        decision.inputs["daily_divisor"],
        decision.inputs["hours_paid_apart"],
        decision.status.value,
        decision.amount,
    ) == (band, "true", Decimal(8), Decimal(26), "no", "final", Decimal(amount))


def test_one_day_whatever_its_hours() -> None:
    """An event of one turn and no hours still pays the day: 4.86."""
    event = HolidayWorkEvent(
        _DAY, shifts=1, kind=HolidayWorkKind.REST_DAY, service="recovered"
    )
    decision = _decision(_run(event))

    assert (decision.inputs["hours"], decision.amount) == (Decimal(0), Decimal("4.86"))


@pytest.mark.parametrize(
    ("service", "amount"),
    [("recovered", "4.91"), ("recovered_after_seven_days", "7.37")],
)
def test_the_scatti_enter_the_daily_quota(service: str, amount: str) -> None:
    """Art. 23: one scatto of 15.00, (1262.86 + 15.00) / 26."""
    seniority = SeniorityFact(40, _DAY, SenioritySource.EMPLOYER_RECORDS)
    decision = _decision(_run(_rest_day(service), seniority=seniority))

    assert decision.inputs["daily_base_monthly"] == Decimal("1277.86")
    assert decision.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("service", "amount"),
    [("recovered", "5.74"), ("recovered_after_seven_days", "8.61")],
)
def test_the_five_day_week_divides_by_22(service: str, amount: str) -> None:
    """Art. 10: 1262.86 / 22 x 10% = 5.74; x 15% = 8.61."""
    decision = _decision(_run(_rest_day(service), days=5))

    assert (decision.inputs["daily_divisor"], decision.amount) == (
        Decimal(22),
        Decimal(amount),
    )


def test_the_recovery_must_be_stated() -> None:
    """Which rate applies is a fact of the rota: no service, no derivation."""
    with pytest.raises(InvalidInputError, match="by the service") as error:
        _run(_rest_day(None))

    assert error.value.field == "HolidayWorkEvent.service"


@pytest.mark.census("vigilanza-privata-assiv")
@pytest.mark.parametrize(
    ("service", "band", "amount"),
    [
        ("recovered", "GPG_RIPOSO_SETTIMANALE", "16.37"),
        ("recovered_after_seven_days", "GPG_RIPOSO_SETTIMANALE_OLTRE_7", "21.83"),
    ],
)
def test_gpg_rest_day_daily_quota(service: str, band: str, amount: str) -> None:
    """Art. 73: level 4, 1418.88 / 26 x 30% = 16.37; x 40% = 21.83."""
    decision = _decision(
        _run(_rest_day(service), ccnl="vigilanza-privata-assiv", level="4")
    )

    assert (
        decision.inputs["band_code"],
        decision.inputs["per_day"],
        decision.inputs["daily_base_monthly"],
        decision.inputs["daily_divisor"],
        decision.inputs["hours_paid_apart"],
        decision.amount,
    ) == (band, "true", Decimal("1418.88"), Decimal(26), "no", Decimal(amount))


def test_gpg_rest_day_requires_recovery_timing() -> None:
    """The caller must supply which of art. 73's alternatives applies."""
    with pytest.raises(InvalidInputError, match="by the service"):
        _run(_rest_day(None), ccnl="vigilanza-privata-assiv", level="4")
