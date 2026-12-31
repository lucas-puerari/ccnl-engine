"""The notices of an episode on the measure and the payer of the INPS indemnity."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import classify_days
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.indemnity.models import FixedTermSickLimit
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.issue.rules import fixed_term_fact, payer_issues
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


def test_a_known_payer_clause_asks_for_the_missing_contract_fact() -> None:
    """An unstated contract fact rather than a silent clause leaves the payer open."""
    ccnl = _RULES.ccnl.model_copy(update={"seasonal_advanced": False})
    issues = payer_issues(_EPISODE, _PAY, replace(_RULES, ccnl=ccnl))
    assert [
        (i.code, i.fact) for i in issues if i.code == "inps_seasonal_payer_unknown"
    ] == [("inps_seasonal_payer_unknown", "peak_period")]


def test_a_direct_fixed_term_indemnity_requests_agricultural_days() -> None:
    """The agricultural register fact is distinct from general prior worked days."""
    limit = FixedTermSickLimit(short_work_days=30, paid_directly=True)
    inps = _RULES.inps.model_copy(update={"fixed_term": limit})
    issue = fixed_term_fact(_EPISODE, replace(_RULES, inps=inps, fixed_term=True))
    assert issue is not None
    assert (issue[0], issue[2]) == (
        "sickness_agricultural_days_unknown",
        "agricultural_days",
    )
