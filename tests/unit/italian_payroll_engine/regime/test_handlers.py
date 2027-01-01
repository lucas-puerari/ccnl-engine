"""Direct checks of preferential regime coverage and outcomes."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import BonusEvent, NightShiftEvent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.regime.handlers import (
    _coverage,
    _nurse_outcome,
    apply_preferential_regime,
)
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.regime.nurse.rules import nurse_regime
from italian_payroll_engine.regime.requirement.rules import RegimeFacts
from italian_payroll_engine.regime.room.rules import SubstituteRoom
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from tests.unit.italian_payroll_engine.regime.test_nurse_overtime import (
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


def test_an_unknown_private_nurse_gets_a_sourced_notice_and_decision() -> None:
    """An undeclared private eligibility produces a sourced nonblocking notice.

    The decision exposes the gross amount and the nursing F24 code.
    """
    regime = _regime()
    outcome = _nurse_outcome(regime, _ctx(), D(100), "overtime_earning", "policy")
    assert outcome.issue is not None
    assert outcome.issue.source == regime.source
    assert outcome.issue.blocks is False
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


def test_a_renewal_increment_takes_the_substitute_rate_up_to_the_room() -> None:
    """5% on the 60 of room left of 100: 3.00; the other 40 are ordinary."""
    facts = RegimeFacts(
        prior_income=D(20000),
        sector=EmploymentSector.PRIVATE,
        waived_regimes=frozenset(),
    )
    ctx = replace(
        _ctx(),
        worker_facts=facts,
        rinnovo_regime=load_variable_pay_rules(2026).rinnovo,
        substitute_room=SubstituteRoom(renewal=D(60), minimum=D(0), work_time=D(0)),
    )
    event = BonusEvent(
        _DAY,
        D(100),
        kind="contract_renewal",
        agreement_signed_on=date(2025, 3, 1),
    )

    outcome = apply_preferential_regime(
        event, "contract_renewal_earning", True, ctx, D(100), "policy"
    )

    assert outcome is not None
    assert (outcome.renewal_taxed, outcome.ordinary_amount, outcome.cap_used) == (
        D(60),
        D(40),
        D(0),
    )
    assert outcome.decision.amount == D("3.00")
    assert outcome.decision.inputs["taxable_left"] == D(60)
    assert outcome.decision.inputs["agreement_signed_on"] == "2025-03-01"
    assert (
        apply_preferential_regime(
            event, "contract_renewal_earning", False, ctx, D(100), "policy"
        )
        is None
    )


def test_nurse_overtime_is_assessed_by_its_own_outcome() -> None:
    """The tax waits for the contributions: the gross is carried."""
    ctx = replace(_ctx(), nurse_overtime_regime=_regime())

    outcome = apply_preferential_regime(
        _EXTRA, "overtime_earning", False, ctx, D(100), "policy"
    )

    assert outcome == _nurse_outcome(
        _regime(), ctx, D(100), "overtime_earning", "policy"
    )
    assert outcome is not None
    assert outcome.decision.inputs["gross"] == D(100)
