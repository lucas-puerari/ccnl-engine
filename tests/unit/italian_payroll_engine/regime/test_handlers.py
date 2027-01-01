"""Direct checks of preferential regime coverage and outcomes."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import BonusEvent, NightShiftEvent, OvertimeEvent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.regime.handlers import (
    _coverage,
    _nurse_outcome,
    apply_preferential_regime,
)
from italian_payroll_engine.regime.models import EmployerActivity, EmploymentSector
from italian_payroll_engine.regime.nurse.rules import NurseOvertimeBasis, nurse_regime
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
    assert outcome.issue.capability == outcome.decision.capability
    assert outcome.ordinary_amount == D(100)
    assert outcome.nurse_overtime_gross == D(0)
    assert outcome.decision.inputs["gross"] == D(100)
    assert outcome.decision.inputs["f24_code"] == "1069"
    assert "f24_ep_code" not in outcome.decision.inputs


def test_work_time_coverage_preserves_the_night_shift_event() -> None:
    """The coverage carries the event whose eligibility will be assessed."""
    ctx = replace(
        _ctx(),
        work_time_regime=load_variable_pay_rules(2026).notte_festivi_turni,
        work_time_cap=RegimeCapAccount(),
    )
    event = NightShiftEvent(_DAY, supplement_amount=D(100))

    coverage = _coverage(event, "night_holiday_shift_earning", False, ctx, D(100))

    assert coverage is not None
    assert coverage.event is event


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


def test_a_night_supplement_uses_the_work_time_cap_not_the_renewal_base() -> None:
    """Of the EUR 1,500 cap, EUR 1,440 are used; tax EUR 60 at 15%."""
    ctx = replace(
        _ctx(),
        worker_facts=RegimeFacts(
            prior_income=D(20000),
            sector=EmploymentSector.PRIVATE,
            activity=EmployerActivity.OTHER,
        ),
        work_time_regime=load_variable_pay_rules(2026).notte_festivi_turni,
        work_time_cap=RegimeCapAccount(used=D(1440)),
    )
    event = NightShiftEvent(_DAY, supplement_amount=D(100))

    outcome = apply_preferential_regime(
        event, "night_holiday_shift_earning", False, ctx, D(100), "policy"
    )

    assert outcome is not None
    assert outcome.cap_used == D(60)
    assert outcome.renewal_taxed == D(0)
    assert outcome.ordinary_amount == D(40)
    assert outcome.decision.amount == D("9.00")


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
    (intent,) = outcome.intents
    assert intent.policy_decision_id == "policy"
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


def test_public_nurse_overtime_settles_the_change_in_cumulative_tax() -> None:
    """At 10% contributions, EUR 10.05 and 12.12 net to 9.04 and 10.91.

    The contribution increment is 1.21 - 1.01 = 0.20. At 5%, the
    separately rounded tax totals are 0.55 and 0.45, so the posting is 0.10.
    """
    regime, facts = nurse_regime(
        load_ccnl(_REQUEST.employment.ccnl_id).parameters,
        load_variable_pay_rules(2026).nurse_overtime,
        _REQUEST.calculation_request(),
        RegimeFacts(),
    )
    assert regime is not None
    ctx = replace(
        _ctx(),
        worker_facts=facts,
        nurse_overtime_regime=regime,
        nurse_overtime_basis=NurseOvertimeBasis(rate=D("0.10"), before=D("10.05")),
    )

    outcome = apply_preferential_regime(
        OvertimeEvent(_DAY, D("0.10")),
        "overtime_earning",
        False,
        ctx,
        D("2.07"),
        "policy",
    )

    assert outcome is not None
    assert outcome.nurse_overtime_taxed == D("1.87")
    assert outcome.decision.inputs["employee_contributions"] == D("0.20")
    assert outcome.decision.amount == D("0.10")
    assert outcome.decision.inputs["f24_ep_code"] == "176E"
    (intent,) = outcome.intents
    assert intent.amount == D("0.10")
    assert intent.policy_decision_id == "policy"
