"""Waiting days paid whole to the others and not to an apprentice left out."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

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
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="synthetic test"),),
)
_CCNL = SicknessRules(
    carenza_integration_rate=Decimal(1),
    full_pay_integration_rate=Decimal(1),
    apprentices_excluded=True,
)


@pytest.mark.parametrize(
    ("apprentice", "expected"),
    [
        pytest.param(True, ("100.00", "0"), id="apprentice-left-out"),
        pytest.param(False, ("300.00", "300.00"), id="paid-whole"),
    ],
)
def test_the_days_off_of_an_apprentice_left_out(
    *, apprentice: bool, expected: tuple[str, str]
) -> None:
    """EUR 100 a day, Wednesday 10 to Friday 12 June, Thursday and Friday off."""
    terms = SicknessTerms(
        rules=SickPayRules(_INPS, True, _CCNL),
        quota=DailyQuota(
            DailyDivisorMethod.BY_26,
            Decimal(26),
            days_off=frozenset({3, 4, 5, 6}),
        ),
        chain=MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=()),
        apprentice=apprentice,
    )
    episode = SicknessEpisode("e", date(2026, 6, 10), date(2026, 6, 12))
    pay = episode_pay(episode, (episode.started_on, episode.ended_on), terms)
    assert pay is not None
    assert (pay.absence, pay.carenza) == tuple(Decimal(value) for value in expected)
