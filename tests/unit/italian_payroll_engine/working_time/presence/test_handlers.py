"""The pay of the work asked for in a night of presence.

Lavoro domestico art. 11 c. 2, tabella C of 2026: level B is paid 7.01 an
hour, with 20% more between 22 and 6 and 60% more on a weekly rest or
holiday.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.handlers import FringeThreshold
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.presence.handlers import (
    NIGHT_PREMIUM,
    PRESENCE_WORK,
    PresenceTerms,
    _handle_presence_work,
)
from italian_payroll_engine.working_time.presence.inputs import PresenceWorkEvent
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_DAY = date(2026, 3, 10)
_RULE = present(
    present(load_ccnl("lavoro-domestico-non-convivente").work_rules).presence_work
)
_TERMS = PresenceTerms(_RULE, "PRESENZA_NOTTE", "domestico", "2026.1")


def _ctx(terms: PresenceTerms | None = _TERMS) -> _EventHandlerCtx:
    ctx = event_context(
        CompetencePeriod(year=2026, month=3),
        date(2026, 3, 27),
        bundled_policies(),
        PolicyContext(year=2026, as_of=_DAY),
        FringeThreshold(Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"),
    )
    return replace(ctx, evt_id="ev1", presence=terms)


def _event(
    *,
    night: str = "2",
    level: str = "B",
    rest: bool = False,
    day: date = _DAY,
) -> PresenceWorkEvent:
    return PresenceWorkEvent(day, Decimal(3), Decimal(night), level, rest)


@pytest.mark.parametrize(
    ("night", "rest", "rate", "premium_hours", "gross"),
    [
        # 3 x 7.01 = 21.03, plus 2 x 7.01 x 20% = 2.804.
        ("2", False, "0.20", "2", "23.83"),
        ("0", False, "0.20", "0", "21.03"),
        # All three hours at 60%: 21.03 + 12.618, no night premium on top.
        ("2", True, "0.60", "3", "33.65"),
    ],
)
def test_the_hours_are_paid_with_one_premium(
    night: str, *, rest: bool, rate: str, premium_hours: str, gross: str
) -> None:
    """At the pay of the level of the work, into every base."""
    effect = _handle_presence_work(_event(night=night, rest=rest), _ctx())

    (item,) = effect.items
    (intent,) = effect.intents
    assert (item.item_id, item.quantity, item.amount) == (
        "ev1",
        Decimal(3),
        Decimal(gross),
    )
    assert (intent.account, intent.amount) == (
        AccountKind.CASH_EARNINGS,
        Decimal(gross),
    )
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        Decimal(gross),
        Decimal(gross),
        Decimal(gross),
    )
    (decision,) = effect.decisions
    assert decision.reason_code == PRESENCE_WORK
    assert decision.status is CalculationStatus.FINAL
    assert (decision.rule, decision.rule_version) == ("domestico", "2026.1")
    assert decision.source == _RULE.provenance.location
    assert decision.amount == Decimal(gross)
    assert dict(decision.inputs) == {
        "level": "B",
        "hourly_rate": Decimal("7.01"),
        "hours": Decimal(3),
        "premium_rate": Decimal(rate),
        "premium_hours": Decimal(premium_hours),
    }
    assert bool(effect.issues) is (night == "2" and not rest)


def test_the_night_premium_is_noticed_with_both_amounts() -> None:
    """The clause does not name the premiums: the reading is declared."""
    effect = _handle_presence_work(_event(), _ctx())

    (issue,) = effect.issues
    assert issue.code == NIGHT_PREMIUM
    assert issue.capability == "presence_work"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.blocks is False
    assert issue.message == (
        "the work in the presence is paid 23.83 EUR, with the premium of the "
        "hours between 22 and 6; 21.03 EUR without it. The CCNL grants 'le "
        "eventuali maggiorazioni contrattuali' without naming them"
    )


@pytest.mark.parametrize(
    ("terms", "ruleset"),
    [(None, None), (replace(_TERMS, rule=None), "domestico")],
    ids=["no-terms", "no-rule"],
)
def test_a_ccnl_without_the_rule_pays_nothing(
    terms: PresenceTerms | None, ruleset: str | None
) -> None:
    """The caller states overtime instead."""
    with pytest.raises(MissingRuleError, match="pays no work in a night") as error:
        _handle_presence_work(_event(), _ctx(terms))

    assert error.value.feature == "presence_work"
    assert error.value.as_of == _DAY
    assert error.value.ruleset == ruleset
    assert error.value.remediation == "state the hours as an OvertimeEvent"


def test_a_worker_not_paid_for_a_presence_is_refused() -> None:
    """Level B is a level of work, not of presence."""
    terms = replace(_TERMS, level_code="B")

    with pytest.raises(InvalidInputError) as error:
        _handle_presence_work(_event(), _ctx(terms))

    assert (error.value.field, error.value.feature) == (
        "PresenceWorkEvent",
        "presence_work",
    )
    assert str(error.value) == (
        "level B is not paid for a presence: a PresenceWorkEvent is of level "
        "PRESENZA_NOTTE"
    )


def test_a_level_of_work_without_an_hourly_pay_is_refused() -> None:
    """The message lists the levels of tabella C."""
    with pytest.raises(InvalidInputError) as error:
        _handle_presence_work(_event(level="Z"), _ctx())

    assert error.value.field == "PresenceWorkEvent.level_code"
    assert str(error.value) == (
        "level Z has no hourly pay for the work in a presence; the CCNL has "
        f"{', '.join(_RULE.hourly_rates)}"
    )


def test_a_day_before_the_table_has_no_rate() -> None:
    """The rate is the one in force on the day."""
    with pytest.raises(MissingRuleError) as error:
        _handle_presence_work(_event(day=date(2000, 1, 3)), _ctx())

    assert error.value.feature == "presence_work"
    assert error.value.ruleset == "domestico"
