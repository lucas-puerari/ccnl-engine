"""Direct checks of separately priced fuel and breakfast travel claims."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import FuelMileage, TravelAllowanceEvent
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.working_time.travel.rules import (
    _breakfast_quota,
    fuel_refund_parts,
    quota_amount,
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
    with pytest.raises(MissingRuleError, match="no breakfast quota") as missing:
        _breakfast_quota(claim, quota.model_copy(update={"breakfast": None}))
    assert (missing.value.as_of, missing.value.feature) == (_DAY, "travel_allowance")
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
        with pytest.raises(MissingRuleError, match="no fuel mileage formula") as raised:
            fuel_refund_parts(event, rule_terms)
        assert (raised.value.as_of, raised.value.feature) == (
            event.event_date,
            "travel_allowance",
        )
    # The formula applies from its first day included.
    first = replace(claim, event_date=rule.from_day)
    assert fuel_refund_parts(first, terms)[:2] == (Decimal(42), Decimal(42))


def test_a_claimed_breakfast_is_added_to_the_quotas_of_the_day() -> None:
    """One lunch and a breakfast are the two quotas together."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    assert work.travel_allowance is not None
    quota = work.travel_allowance.quotas
    assert quota is not None
    lunch = replace(_BASE, meals=1, overnight=False, hours_away=Decimal(13))
    without = quota_amount(lunch, quota, _AGREEMENT)
    with_it = quota_amount(replace(lunch, breakfast=True), quota, _AGREEMENT)
    assert with_it - without == Decimal("2.19")
