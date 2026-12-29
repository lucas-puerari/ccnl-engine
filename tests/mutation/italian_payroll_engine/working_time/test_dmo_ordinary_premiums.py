"""Hand oracle: the premiums on ordinary hours of DMO, March 2026, level IV.

Testo Unico 29 September 2025: art. 134 (p. 43) ordinary night 15%; art.
136 c. 7 (p. 43) Sunday 30%; art. 139 (p. 44) weekly rest day 30%; art.
138 (p. 44) holidays as straordinario festivo, 30% of art. 132 with the
hour paid apart.  Hourly base: art. 189 normale retribuzione over 168 (art.
194): 1781.68 / 168 = 10.6052; 8 h x 30% = 25.45, 8 h x 15% = 12.73.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_HOURS = Decimal(8)


def _run(event: object) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="dmo-federdistribuzione",
            level_code="IV",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(event,),  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.census("dmo-federdistribuzione")
@pytest.mark.parametrize(
    ("event", "capability", "band", "amount"),
    [
        (
            HolidayWorkEvent(
                date(2026, 3, 15), hours=_HOURS, kind=HolidayWorkKind.SUNDAY
            ),
            "holiday_work",
            "DMO_DOMENICA",
            "25.45",
        ),
        (
            HolidayWorkEvent(
                date(2026, 3, 22), hours=_HOURS, kind=HolidayWorkKind.REST_DAY
            ),
            "holiday_work",
            "DMO_RIPOSO",
            "25.45",
        ),
        (
            HolidayWorkEvent(date(2026, 3, 19), hours=_HOURS),
            "holiday_work",
            "DMO_FESTIVO",
            "25.45",
        ),
        (
            NightShiftEvent(date(2026, 3, 10), hours=_HOURS),
            "night_work",
            "DMO_NOTTURNO",
            "12.73",
        ),
    ],
)
def test_the_ordinary_hour_premiums(
    event: object, capability: str, band: str, amount: str
) -> None:
    """The band of each kind of work on the 1781.68 / 168 hour."""
    (decision,) = (
        d
        for d in _run(event).decisions
        if d.capability == capability and d.reason_code == "ccnl_supplement_applied"
    )

    assert (decision.inputs["band_code"], decision.amount) == (band, Decimal(amount))
    assert decision.inputs["hourly_base_monthly"] == Decimal("1781.68")


def _with_superminimo(event: object) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="dmo-federdistribuzione",
            level_code="IV",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            individual_elements=(
                IndividualElement(
                    "superminimo", Decimal(168), absorbable=True, as_of=date(2026, 1, 1)
                ),
            ),
            events=(event,),  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.census("dmo-federdistribuzione")
def test_the_night_premium_is_on_the_actual_pay() -> None:
    """Art. 134: the 15% on the retribuzione di fatto, the superminimo in it.

    A superminimo of 168.00 a month adds 1.00 to the hourly base (divisor 168):
    8 night hours take 8 x 1.00 x 15% = 1.20 more; the Sunday premium on the
    normale retribuzione of art. 189 does not move.
    """
    night = NightShiftEvent(date(2026, 3, 10), hours=_HOURS)
    sunday = HolidayWorkEvent(
        date(2026, 3, 15), hours=_HOURS, kind=HolidayWorkKind.SUNDAY
    )

    def amount(result: PeriodResult, capability: str) -> Decimal:
        (decision,) = (
            d
            for d in result.decisions
            if d.capability == capability and d.reason_code == "ccnl_supplement_applied"
        )
        assert decision.amount is not None
        return decision.amount

    assert amount(_with_superminimo(night), "night_work") - amount(
        _run(night), "night_work"
    ) == Decimal("1.20")
    assert amount(_with_superminimo(sunday), "holiday_work") == amount(
        _run(sunday), "holiday_work"
    )
