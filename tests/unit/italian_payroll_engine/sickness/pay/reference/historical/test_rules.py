"""The preceding month's normal net wage as a sick-pay comparator."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.reference.historical.rules import (
    comparator_amount,
    historical_gross,
    historical_pay_issues,
)
from italian_payroll_engine.sickness.term.rules import SicknessTerms

_DAY = date(2026, 3, 5)


@pytest.mark.parametrize(
    ("clause", "prior_net", "expected_quota", "missing_fact"),
    [
        pytest.param(None, None, 120, False, id="no-sickness-rule"),
        pytest.param(False, None, 120, False, id="no-prior-wage-clause"),
        pytest.param(True, None, 120, True, id="required-prior-wage-unstated"),
        # EUR 900 net / (1 - 10%) contributions x 1/10 month = EUR 100.
        pytest.param(True, Decimal(900), 100, False, id="stated-prior-wage"),
    ],
)
def test_prior_wage_comparator_falls_back_to_current_wage(
    clause: bool | None,
    prior_net: Decimal | None,
    expected_quota: int,
    missing_fact: bool,
) -> None:
    """Only a required but unstated prior wage makes the fallback provisional."""
    rules = None
    if clause is not None:
        ccnl = SicknessRules(
            carenza_integration_rate=Decimal(1),
            full_pay_integration_rate=Decimal(1),
            prior_net_pay_provenance=(
                RuleProvenance(status=ProvenanceStatus.MISSING) if clause else None
            ),
        )
        rules = SickPayRules(load_sick_pay_rates(), True, ccnl)
    terms = SicknessTerms(rules=rules, employee_rate=Decimal("0.10"))
    episode = SicknessEpisode(
        "sick", _DAY, _DAY, prior_normal_net_monthly_pay=prior_net
    )

    gross = historical_gross(episode, terms)
    assert comparator_amount(Decimal(120), gross, Decimal("0.1")) == expected_quota
    issues = historical_pay_issues(episode, terms)

    if not missing_fact:
        assert issues == ()
        return

    (issue,) = issues
    assert issue.code == "sickness_historical_wage_unknown"
    assert issue.fact == "prior_normal_net_monthly_pay"
    assert issue.cause is IssueCause.FACT
    assert issue.capability == "sickness"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.message == (
        "The current normal wage stands in for the preceding month's normal net pay; "
        "state prior_normal_net_monthly_pay."
    )
