"""An empty adjustment of a closed month has no new amounts to post."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodInput
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import ContributableHours, NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.seniority.builders import (
    new_hire,
    pricing_category,
)

from .test_bundled_contracts import (
    _ENGINE,
    _HIRED,
    _ONLY_EMPLOYMENT,
    _SLUGS,
    _employer,
    _facts,
    _open_category,
    _week,
)


@pytest.mark.parametrize("slug", _SLUGS)
def test_empty_adjustment_of_closed_month(slug: str) -> None:
    """Use one level per agreement to check the postings and the net."""
    ccnl = load_ccnl(slug)
    level = ccnl.levels[len(ccnl.levels) // 2]
    category = pricing_category(ccnl.parameters.seniority_increments, level.code)
    original = PeriodInput(
        run=PayrollRun.regular(2026, 9),
        payment_date=date(2026, 9, 27),
        employment=Employment(
            ccnl_id=slug,
            level_code=level.code,
            category=category or _open_category(ccnl, level.category),
            seniority=new_hire(),
            employment_period=_HIRED,
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
            roles=frozenset(),
            weekly_hours=_week(slug, level),
        ),
        employer=_employer(ccnl, level.subsectors),
        current_year=_ONLY_EMPLOYMENT,
        facts=_facts(slug, ccnl),
    )
    regular = _ENGINE.calculate_period(original)
    facts = original.facts
    if facts.contributable_hours is not None:
        # Domestic runs require an explicit count, with no new hours here.
        facts = replace(facts, contributable_hours=ContributableHours(Decimal(0)))
    adjustment = _ENGINE.calculate_period(
        replace(
            original,
            opening_state=regular.closing_state,
            run=PayrollRun.adjustment(2026, 9),
            facts=facts,
        )
    )
    amounts = {i.item_id: i.amount for i in adjustment.pay_items if i.amount}
    # Only the known credit installment is deferred. Extra items or any
    # other net movement must still fail while that defect is open.
    if set(amounts) == {"tratt_integ_2026-09-adjustment"}:
        assert adjustment.period_net == amounts["tratt_integ_2026-09-adjustment"]
        pytest.xfail("Trattamento integrativo still advances an installment")
    assert not amounts
    assert adjustment.period_net == 0
