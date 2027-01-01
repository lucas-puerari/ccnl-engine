"""Direct checks of preferential regime coverage and outcomes."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import NightShiftEvent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.regime.handlers import (
    _coverage,
    _nurse_outcome,
    apply_preferential_regime,
)
from italian_payroll_engine.regime.nurse.rules import nurse_regime
from italian_payroll_engine.regime.requirement.rules import RegimeFacts
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from tests.mutation.italian_payroll_engine.regime.test_nurse_overtime import (
    _DAY,
    _EXTRA,
    _PRIVATE,
    _REQUEST,
)

if TYPE_CHECKING:
    from italian_payroll_engine.regime.models import PreferentialTaxRegime

D = Decimal


def _regime() -> PreferentialTaxRegime:
    regime, _ = nurse_regime(
        load_ccnl(_PRIVATE.ccnl_id).parameters,
        load_variable_pay_rules(2026).nurse_overtime,
        replace(_REQUEST, employment=_PRIVATE).calculation_request(),
        RegimeFacts(),
    )
    assert regime is not None
    return regime


def _ctx() -> _EventHandlerCtx:
    return _EventHandlerCtx(
        evt_id="event",
        cp=CompetencePeriod(year=2026, month=3),
        payment_date=_REQUEST.payment_date,
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=_DAY),
        fringe_threshold=FringeThreshold(
            D(1000), False, D(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=D(0),
        cumulative_taxed=D(0),
        worker_facts=RegimeFacts(),
    )


def test_nurse_coverage_preserves_overtime_event() -> None:
    """Coverage retains the actual cash overtime event."""
    ctx = replace(_ctx(), nurse_overtime_regime=_regime())
    coverage = _coverage(_EXTRA, "overtime_earning", False, ctx, D(100))
    assert coverage is not None
    assert coverage.event is _EXTRA


def test_unknown_private_nurse_notice_cites_source_and_does_not_block() -> None:
    """An undeclared private eligibility produces a sourced nonblocking notice."""
    regime = _regime()
    outcome = _nurse_outcome(regime, _ctx(), D(100), "overtime_earning", "policy")
    assert outcome.issue is not None
    assert outcome.issue.source == regime.source
    assert outcome.issue.blocks is False


def test_nurse_decision_records_gross_and_f24_code() -> None:
    """The decision exposes the gross amount and the nursing F24 code."""
    outcome = _nurse_outcome(_regime(), _ctx(), D(100), "overtime_earning", "policy")
    assert outcome.decision.inputs["gross"] == D(100)
    assert outcome.decision.inputs["f24_code"] == "1069"


def test_uncapped_work_time_without_account_assesses_unknown_income() -> None:
    """Missing income yields an issue even when there is no cap account."""
    regime = _regime().model_copy(
        update={
            "regime_id": "notte_festivi_turni",
            "eligible_kinds": frozenset({"night_earning"}),
            "annual_cap": None,
            "income_ceiling": D(40000),
            "income_reference_year": 2025,
        }
    )
    ctx = replace(_ctx(), work_time_regime=regime)
    outcome = apply_preferential_regime(
        NightShiftEvent(_DAY, D(1)), "night_earning", False, ctx, D(100), "policy"
    )
    assert outcome is not None
    assert outcome.issue is not None
    assert outcome.ordinary_amount == D(100)
