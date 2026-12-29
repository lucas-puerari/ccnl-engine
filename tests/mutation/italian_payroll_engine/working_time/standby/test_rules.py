"""Travel of the standby calls and managers without standby, on made-up rules.

An hour of 10.00: 1,730.00 a month over 173.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import StandbyEvent, StandbyKind
from italian_payroll_engine.working_time.standby.models import (
    StandbyManagers,
    StandbyRules,
)
from italian_payroll_engine.working_time.standby.rules import (
    reject_manager,
    standby_issues,
    travel_pay,
)

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 6, 9)
_MANAGERS = StandbyManagers(role="manager", levels=("A", "B"))


def _rules(
    share: Decimal | None = Decimal("0.85"),
    managers: StandbyManagers | None = _MANAGERS,
) -> StandbyRules:
    return StandbyRules.model_construct(
        travel_share=share, managers=managers, in_tfr_base=False
    )


def _hourly(level: str = "C", roles: frozenset[str] | None = None) -> HourlyTerms:
    def base(day: date, field: str, feature: str) -> SimpleNamespace:
        assert (day, field, feature) == (_DAY, "StandbyEvent.travel_hours", "standby")
        return SimpleNamespace(rate=Decimal("10.00"))

    terms = SimpleNamespace(level_code=level, roles=roles, ruleset="ccnl/x", base=base)
    return cast("HourlyTerms", terms)


def _event(calls: int = 0, travel: Decimal | None = None) -> StandbyEvent:
    return StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(8), calls, travel)


def test_the_travel_takes_the_share_of_the_hour() -> None:
    """3 x 85% x 10.00 = 25.50; nothing without hours."""
    assert travel_pay(_event(1, Decimal(3)), _rules(), _hourly()) == Decimal("25.50")
    assert travel_pay(_event(1, Decimal(0)), _rules(), _hourly()) == Decimal(0)
    assert travel_pay(_event(1), _rules(None), _hourly()) == Decimal(0)


def test_travel_hours_without_a_rule_are_rejected() -> None:
    """The CCNL that sets no pay for them says what to do."""
    with pytest.raises(MissingRuleError) as raised:
        travel_pay(_event(1, Decimal(3)), _rules(None), _hourly())
    assert str(raised.value).endswith(
        "the CCNL sets no pay for the travel of a standby call"
    )
    assert raised.value.as_of == _DAY
    assert raised.value.feature == "standby"
    assert raised.value.ruleset == "ccnl/x"
    assert raised.value.remediation == (
        "state the hours with the event of the work they count as"
    )


def test_calls_without_travel_hours_are_asked() -> None:
    """Only with calls, a rule and no hours stated."""
    (issue,) = standby_issues(_event(2), _rules(), _hourly())
    assert issue.code == "standby_travel_hours_unknown"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert (issue.fact, issue.capability) == ("travel_hours", "standby")
    assert issue.message == (
        "the standby of 2026-06-09 has 2 calls and no hours of travel, which the "
        "CCNL pays 85% of the hour: state StandbyEvent.travel_hours, 0 for "
        "interventions from remote"
    )
    assert standby_issues(_event(0), _rules(), _hourly()) == []
    assert standby_issues(_event(2, Decimal(0)), _rules(), _hourly()) == []
    assert standby_issues(_event(2), _rules(None), _hourly()) == []


def test_a_manager_is_rejected() -> None:
    """The role alone, whatever the level."""
    with pytest.raises(MissingRuleError) as raised:
        reject_manager(_event(), _rules(), _hourly("C", frozenset({"manager", "x"})))
    assert str(raised.value).endswith(
        "the CCNL leaves the role 'manager' out of the standby pay"
    )
    assert raised.value.as_of == _DAY
    assert raised.value.feature == "standby"
    assert raised.value.ruleset == "ccnl/x"
    assert raised.value.remediation == (
        "pay what the employer agreed with the worker as a bonus"
    )
    reject_manager(_event(), _rules(), _hourly("A", frozenset({"x"})))
    reject_manager(_event(), _rules(), _hourly("A"))
    reject_manager(_event(), _rules(managers=None), _hourly("A", frozenset({"x"})))


def test_a_level_that_may_be_a_manager_is_asked_the_roles() -> None:
    """Level B without stated roles; not with them, nor at level C."""
    (issue,) = standby_issues(_event(), _rules(), _hourly("B"))
    assert (issue.code, issue.fact) == ("standby_manager_unknown", "roles")
    assert issue.message == (
        "the CCNL pays no standby to the role 'manager', which a worker of level "
        "B may hold: state Employment.roles; the standby is paid meanwhile"
    )
    assert issue.blocks is True
    rules = _rules()
    assert rules.managers is not None
    unnamed = rules.managers.model_copy(update={"identified": False})
    (notice,) = standby_issues(_event(), _rules(managers=unnamed), _hourly("B"))
    assert notice.message == issue.message
    assert notice.blocks is False
    assert standby_issues(_event(), _rules(), _hourly("B", frozenset())) == []
    assert standby_issues(_event(), _rules(), _hourly("C")) == []
    assert standby_issues(_event(), _rules(managers=None), _hourly("B")) == []


@pytest.mark.parametrize("hours", [Decimal(-1), Decimal(745)])
def test_the_hours_of_travel_are_bounded(hours: Decimal) -> None:
    """From zero to the hours of a month."""
    with pytest.raises(InvalidInputError, match=r"StandbyEvent\.travel_hours"):
        _event(1, hours)
