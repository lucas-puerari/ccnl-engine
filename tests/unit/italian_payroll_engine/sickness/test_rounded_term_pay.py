"""Direct cases for fixed-term sick-pay banks and missing term dates."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.cumulation.contract.rules import (
    _contract_facts_issue,
)
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.contract.rounded.models import (
    RoundedTermPay,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_RULE = RoundedTermPay(
    full_days_per_month=7,
    reduced_days_per_month=7,
    round_above_days=15,
    provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
)
_HIRE = date(2026, 1, 20)
_END = date(2026, 3, 5)


@pytest.mark.parametrize(
    ("hire", "end", "planned", "expected"),
    [
        (_HIRE, _END, None, 1),
        (_HIRE, date(2026, 3, 7), 3, 2),
        (_HIRE, date(2026, 2, 3), None, 0),
        (None, _END, 3, 3),
        (_HIRE, None, None, None),
    ],
)
def test_rounded_months(
    hire: date | None, end: date | None, planned: int | None, expected: int | None
) -> None:
    """Dated terms round only a remainder above 15 inclusive days."""
    worker = SicknessWorker(
        fixed_term=True, hired_on=hire, term_ends_on=end, contract_months=planned
    )
    assert _RULE.months(worker) == expected
    assert bool(_contract_facts_issue(worker, rounded=_RULE)) == (expected is None)


@pytest.mark.parametrize(
    ("fixed", "rule", "months", "serious", "full", "special"),
    [
        (True, _RULE, 2, None, 14, None),
        (True, _RULE, 1, 365, 7, 14),
        (True, _RULE, None, None, 183, None),
        (True, None, 2, None, 183, None),
        (False, _RULE, 2, None, 183, None),
    ],
)
def test_term_pay_band(
    fixed: bool,
    rule: RoundedTermPay | None,
    months: int | None,
    serious: int | None,
    full: int,
    special: int | None,
) -> None:
    """Pay limits vary with the term but not the protection ceiling."""
    band = SicknessSeniorityBand(
        seniority_months_from=0,
        full_pay_days=183,
        comporto_days=365,
        serious_full_pay_days=serious,
    )
    cumulation = SicknessCumulation(
        window_years=2,
        reduced_integration_rate=Decimal(".75"),
        bands=(band,),
        fixed_term_rounded_pay=rule,
    )
    rules = SicknessRules(
        carenza_integration_rate=Decimal(1),
        full_pay_integration_rate=Decimal(1),
        cumulation=cumulation,
    )
    worker = SicknessWorker(fixed_term=fixed, contract_months=months)
    result = CumulativeTreatment(
        rules, cumulation, SicknessEpisode("s", _HIRE, _END), (), worker
    ).band
    assert result.full_pay_days == full
    assert result.serious_full_pay_days == special
    assert result.comporto_days == 365
    if full != 183:
        assert result.step_rate(2 * full) is None
        assert result.step_rate(2 * full + 1) == 0
