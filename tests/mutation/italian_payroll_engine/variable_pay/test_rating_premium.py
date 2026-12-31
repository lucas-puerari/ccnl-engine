"""Direct checks of the opt-in performance floor and bonus input boundaries."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.variable_pay.rating import handlers
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL

_DAY = date(2026, 3, 10)


def _context(contract: CCNL | None) -> _EventHandlerCtx:
    return Mock(spec=_EventHandlerCtx, hourly=HourlyTerms(ccnl=contract))


def test_ordinary_bonus_does_not_need_a_rating_rule(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Without a selection, pass the caller's bonus through untouched."""
    standard = Mock(return_value=EventEffect())
    monkeypatch.setattr(handlers, "_handle_standard", standard)
    bonus = BonusEvent(_DAY, Decimal(25))
    context = _context(None)
    assert handlers.handle_rating_bonus(bonus, context) is standard.return_value
    standard.assert_called_once_with(bonus, context)


@pytest.mark.parametrize(
    ("slug", "day"),
    [
        (None, _DAY),
        ("metalmeccanico-federmeccanica", _DAY),
        ("sanita-aran", date(2018, 5, 21)),
    ],
)
def test_floor_is_never_imputed_without_a_current_clause(
    slug: str | None, day: date
) -> None:
    """The handler refuses a certified top award on an unconfigured date."""
    contract = None if slug is None else load_ccnl(slug)
    with pytest.raises(InvalidInputError, match="does not specify a rating premium"):
        handlers.handle_rating_bonus(
            BonusEvent(day, Decimal(100), positive_rating_mean=Decimal(500)),
            _context(contract),
        )


@pytest.mark.parametrize(
    ("local", "total"), [(None, 250), (Decimal(20), 250), (Decimal(175), 275)]
)
def test_the_floor_and_local_premium_share_the_standard_posting(
    local: Decimal | None,
    total: int,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The posting receives the adjusted gross once, not the premium twice."""
    standard = Mock(return_value=EventEffect())
    monkeypatch.setattr(handlers, "_handle_standard", standard)
    original = BonusEvent(
        _DAY,
        Decimal(100),
        positive_rating_mean=Decimal(500),
        local_rating_premium=local,
    )
    settled = handlers.handle_rating_bonus(original, _context(load_ccnl("sanita-aran")))
    assert standard.call_args.args[0].amount == total
    (decision,) = settled.decisions
    assert decision.amount == total - 100
    assert decision.source is not None


def test_rating_facts_cannot_be_mixed_with_other_purposes() -> None:
    """The local amount needs the cohort mean and a non-project ordinary award."""
    with pytest.raises(InvalidInputError, match="needs the mean"):
        BonusEvent(_DAY, Decimal(100), local_rating_premium=Decimal(50))
    with pytest.raises(InvalidInputError, match="ordinary non-project bonus"):
        BonusEvent(
            _DAY, Decimal(100), kind="commission", positive_rating_mean=Decimal(500)
        )
    with pytest.raises(InvalidInputError, match="ordinary non-project bonus"):
        BonusEvent(
            _DAY, Decimal(100), project_pay=True, positive_rating_mean=Decimal(500)
        )
