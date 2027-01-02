"""Where a bonus goes: the event, the CCNL, the policy of the item."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from italian_payroll_engine.variable_pay.tfr.rules import (
    BONUS_TFR_UNSTATED,
    bonus_tfr,
    piecework_in_tfr,
)

_IN, _POLICY = Decimal(1000), Decimal(7)
_LOGISTICA = "logistica-trasporto-confetra"


type _Kind = Literal["bonus", "productivity_bonus", "contract_renewal", "commission"]


def _event(
    kind: _Kind = "productivity_bonus", stated: bool | None = None
) -> BonusEvent:
    return BonusEvent(date(2026, 6, 15), _IN, kind=kind, tfr_relevant=stated)


@pytest.mark.parametrize("ccnl_id", [None, "commercio-confcommercio", _LOGISTICA])
def test_the_event_comes_first(ccnl_id: str | None) -> None:
    """Whatever the CCNL and the policy say."""
    ccnl = None if ccnl_id is None else load_ccnl(ccnl_id)
    assert bonus_tfr(ccnl, _event(stated=True), _IN, _POLICY) == (_IN, ())
    assert bonus_tfr(ccnl, _event(stated=False), _IN, _POLICY) == (Decimal(0), ())


def test_the_ccnl_puts_in_the_productivity_bonus() -> None:
    """With the notice; another bonus follows the policy."""
    ccnl = load_ccnl(_LOGISTICA)
    assert bonus_tfr(ccnl, _event(), _IN, _POLICY) == (_IN, (BONUS_TFR_UNSTATED,))
    assert bonus_tfr(ccnl, _event("bonus"), _IN, _POLICY) == (_POLICY, ())


def test_a_closed_list_leaves_the_productivity_bonus_out() -> None:
    """Without a notice; what the event states still comes first."""
    ccnl = load_ccnl("sanita-privata-aiop-aris")
    assert bonus_tfr(ccnl, _event(), _IN, _POLICY) == (Decimal(0), ())
    assert bonus_tfr(ccnl, _event("bonus"), _IN, _POLICY) == (_POLICY, ())
    assert bonus_tfr(ccnl, _event(stated=True), _IN, _POLICY) == (_IN, ())


@pytest.mark.parametrize("ccnl_id", [None, "commercio-confcommercio"])
def test_a_ccnl_without_the_clause_follows_the_policy(ccnl_id: str | None) -> None:
    """No notice either."""
    ccnl = None if ccnl_id is None else load_ccnl(ccnl_id)
    assert bonus_tfr(ccnl, _event(), _IN, _POLICY) == (_POLICY, ())


def test_the_notice() -> None:
    """It names the input and does not stop the run."""
    assert BONUS_TFR_UNSTATED.code == "second_level_bonus_tfr_unstated"
    assert BONUS_TFR_UNSTATED.status is CalculationStatus.FINAL
    assert (BONUS_TFR_UNSTATED.capability, BONUS_TFR_UNSTATED.blocks) == ("tfr", False)
    assert "BonusEvent.tfr_relevant" in BONUS_TFR_UNSTATED.message


@pytest.mark.parametrize("kind", ["commission", "contract_renewal"])
def test_the_other_kinds_have_their_own_place(kind: _Kind) -> None:
    """A commission is in, a renewal increment follows its policy."""
    with pytest.raises(InvalidInputError, match="applies only to the kinds") as e:
        _event(kind, True)
    assert e.value.field == "BonusEvent.tfr_relevant"
    assert e.value.feature == "bonus"
    assert _event("bonus", False).tfr_relevant is False


def test_the_value_is_a_bool() -> None:
    """A word is refused."""
    with pytest.raises(InvalidInputError, match="tfr_relevant") as e:
        _event(stated="yes")  # type: ignore[arg-type]
    assert e.value.feature == "bonus"


@pytest.mark.parametrize(
    ("ccnl_id", "held"),
    [
        (None, True),
        ("metalmeccanico-federmeccanica", True),
        ("chimica-affini-pmi-unionchimica", False),
    ],
)
def test_the_piecework_is_in_unless_the_ccnl_leaves_it_out(
    ccnl_id: str | None, *, held: bool
) -> None:
    """Chimica affini PMI art. 63 has a closed list without it."""
    ccnl = None if ccnl_id is None else load_ccnl(ccnl_id)

    assert piecework_in_tfr(ccnl) is held


def test_a_ccnl_without_a_rule_keeps_the_piecework() -> None:
    """No work rules, or none on the TFR."""
    ccnl = load_ccnl("chimica-affini-pmi-unionchimica")
    assert ccnl.work_rules is not None
    unread = ccnl.work_rules.model_copy(update={"supplement_tfr": None})

    assert piecework_in_tfr(ccnl.model_copy(update={"work_rules": None}))
    assert piecework_in_tfr(ccnl.model_copy(update={"work_rules": unread}))
