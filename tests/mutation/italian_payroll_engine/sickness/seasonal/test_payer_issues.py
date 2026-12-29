"""The notices of an episode on the measure and the payer of the INPS indemnity."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import classify_days
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.issue.rules import payer_issues
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.pay.handlers import EpisodePay

_SPAN = (date(2026, 3, 2), date(2026, 3, 12))
_EPISODE = SicknessEpisode("a", *_SPAN, hospital_stays=(_SPAN,))
_RULES = SickPayRules(
    inps=load_sick_pay_rates(),
    inps_cover=True,
    ccnl=SicknessRules(
        carenza_integration_rate=Decimal(1), full_pay_integration_rate=Decimal(1)
    ),
    seasonal_direct=None,
)
_SEGMENTS = classify_days(_EPISODE, _SPAN, SicknessHistory(), _RULES)
_PAY = EpisodePay(_SEGMENTS, (Decimal(1),) * len(_SEGMENTS))
_WAITING = EpisodePay(_SEGMENTS[:1], (Decimal(1),))


@pytest.mark.parametrize(
    ("pay", "rules", "codes"),
    [
        (
            _PAY,
            _RULES,
            [
                ("sickness_dependants_unknown", "sickness"),
                ("inps_seasonal_payer_unknown", "sickness"),
            ],
        ),
        (
            _PAY,
            replace(_RULES, seasonal_direct=False),
            [("sickness_dependants_unknown", "sickness")],
        ),
        (_WAITING, _RULES, []),
        (_PAY, None, []),
    ],
    ids=["both", "payer-known", "waiting-days", "no-rules"],
)
def test_the_notices_need_a_day_inps_pays(
    pay: EpisodePay, rules: SickPayRules | None, codes: list[tuple[str, str]]
) -> None:
    """The waiting days owe nothing to INPS, so nobody asks who pays them."""
    issues = payer_issues(_EPISODE, pay, rules)
    assert [(i.code, i.capability) for i in issues] == codes
