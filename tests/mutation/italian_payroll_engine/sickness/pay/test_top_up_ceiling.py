"""The ceiling of the top-up of an equivalent week, and the INPS cent carried."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.sickness.pay.insurer.rules import CalendarAdvance
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

if TYPE_CHECKING:
    import pytest

    from italian_payroll_engine.sickness.pay.handlers import EpisodePay

_D = Decimal
_MODULE = "italian_payroll_engine.sickness.pay.handlers."


def _november(
    first: int, last: int, advance: CalendarAdvance | None, room: MonthPay | None = None
) -> EpisodePay:
    inps = InpsSickPayRates(
        carenza_days=3,
        bands=[SickPayBand(day_from=4, day_to=180, rate=_D("0.6666"))],
        annual_max_days=180,
        coverage=(SickPayCoverage(covered=True, source="synthetic test"),),
    )
    ccnl = SicknessRules(
        carenza_integration_rate=_D(1), full_pay_integration_rate=_D(1)
    )
    terms = SicknessTerms(
        rules=SickPayRules(inps, True, ccnl),
        quota=DailyQuota(DailyDivisorMethod.BY_22, _D(22)),
        chain=MonthlyPayChain(_D(2200), _D(0), ()),
    )
    episode = SicknessEpisode("e", date(2026, 11, 11), date(2026, 11, 30))
    span = (date(2026, 11, first), date(2026, 11, last))
    pay = episode_pay(episode, span, terms, room_pay=room, advance=advance)
    assert pay is not None
    return pay


def test_the_cent_of_a_weekend_is_carried_to_the_next_part(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """EUR 80 x 66.66% x 3 days is 159.98: 106.66 on the weekend, then 53.32."""
    monkeypatch.setattr(_MODULE + "episode_daily_base", lambda *_: _D(80))
    advance = CalendarAdvance()

    weekend = _november(14, 15, advance)
    monday = _november(16, 16, advance)

    assert (weekend.absence, weekend.inps) == (_D(0), _D("106.66"))
    assert (monday.absence, monday.inps, monday.integration) == (
        _D("100.00"),
        _D("53.32"),
        _D("46.68"),
    )
    assert _november(16, 16, None).inps == _D("53.33")


def test_the_top_up_follows_the_pay_left_in_the_month(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """EUR 70 left for a quota of 100: INPS 53.33, the employer 16.67."""
    monkeypatch.setattr(_MODULE + "episode_daily_base", lambda *_: _D(80))
    room = MonthPay(
        MonthlyPayChain(_D(2200), _D(0), ()),
        DailyQuota(DailyDivisorMethod.BY_22, _D(22)),
        0,
        _D(0),
        room=_D(70),
        takes_rest=True,
    )
    pay = _november(16, 16, None, room)
    assert (pay.absence, pay.inps, pay.integration) == (
        _D("70.00"),
        _D("53.33"),
        _D("16.67"),
    )
