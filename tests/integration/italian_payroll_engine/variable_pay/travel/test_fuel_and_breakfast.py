"""Direct checks of separately priced fuel and breakfast travel claims."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import FuelMileage, TravelAllowanceEvent
from italian_payroll_engine.variable_pay.travel.inputs import _check_fuel_mileage
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.working_time.travel.rules import (
    _breakfast_quota,
    fuel_refund_parts,
)

_DAY = date(2026, 3, 10)
_AGREEMENT = "sanita-privata-aiop-aris"
_BASE = TravelAllowanceEvent(_DAY, 1, True, "none", distance_km=Decimal(100))
_FUEL = FuelMileage(
    fuel_price=Decimal("1.8"), tolls=Decimal(6), exempt_limit=Decimal(50)
)


def test_quota_only_pays_an_eligible_breakfast() -> None:
    """No claimed breakfast is zero; a claimed breakfast must have a rate."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    assert work.travel_allowance is not None
    quota = work.travel_allowance.quotas
    assert quota is not None
    claim = replace(_BASE, breakfast=True)
    assert _breakfast_quota(_BASE, quota) == Decimal(0)
    assert _breakfast_quota(claim, quota) == Decimal("2.19")
    with pytest.raises(MissingRuleError, match="no breakfast quota"):
        _breakfast_quota(claim, quota.model_copy(update={"breakfast": None}))
    with pytest.raises(MissingRuleError, match="no breakfast quota"):
        _breakfast_quota(replace(claim, abroad=True), quota)


def test_fuel_refund_needs_an_effective_rule_and_caps_only_its_exemption() -> None:
    """A 42 refund remains 42 with no exemption or one above the charge."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    assert work.travel_allowance is not None
    rule = work.travel_allowance.fuel_mileage
    assert rule is not None
    terms = TravelTerms(work.travel_allowance, _AGREEMENT)
    claim = replace(_BASE, fuel_mileage=_FUEL)
    gross, exempt, _ = fuel_refund_parts(claim, terms)
    assert (gross, exempt) == (Decimal(42), Decimal(42))
    assert rule.refund(
        Decimal(100), _FUEL.model_copy(update={"exempt_limit": Decimal(0)})
    ) == (Decimal(42), Decimal(0))
    for event, rule_terms in (
        (claim, None),
        (claim, TravelTerms(None, _AGREEMENT)),
        (
            claim,
            replace(
                terms,
                rules=work.travel_allowance.model_copy(update={"fuel_mileage": None}),
            ),
        ),
        (replace(claim, event_date=date(2020, 10, 8)), terms),
    ):
        with pytest.raises(MissingRuleError, match="no fuel mileage formula"):
            fuel_refund_parts(event, rule_terms)


def test_fuel_inputs_need_a_separate_documented_journey() -> None:
    """An optional fuel claim cannot be duplicated, batched or lack kilometres."""
    _check_fuel_mileage(_BASE)
    _check_fuel_mileage(replace(_BASE, fuel_mileage=_FUEL))
    with pytest.raises(InvalidInputError, match="distance_km"):
        replace(_BASE, fuel_mileage=_FUEL, distance_km=None)
    with pytest.raises(InvalidInputError, match="one journey"):
        replace(_BASE, fuel_mileage=_FUEL, days=2)
    with pytest.raises(InvalidInputError, match="one journey"):
        replace(_BASE, fuel_mileage=_FUEL, daily_amount=Decimal(15))
    with pytest.raises(InvalidInputError, match="one journey"):
        replace(_BASE, fuel_mileage=False)  # type: ignore[arg-type]
