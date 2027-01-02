"""The month validation receives the cash remainder when there is a room."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.month.room.models import MonthRoom
from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.employment.context.models import EffectiveDateContext
from italian_payroll_engine.event.allocation import services
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.event.total.handlers import _EventAccumulator
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.sickness.term.rules import SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue


@pytest.mark.parametrize(
    ("pay", "left"),
    [
        (None, None),
        (Decimal(1782), True),
        (Decimal(1781), False),  # A single euro is rounding, not pay left.
        (Decimal(1780), False),
    ],
)
def test_month_check_distinguishes_cash_from_no_room(
    pay: Decimal | None, left: bool | None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """After a €1,780 deduction, €1,782 leaves €2 and €1,780 leaves zero."""
    first, day = date(2026, 2, 1), date(2026, 2, 28)
    zero = Decimal(0)
    cap = RegimeCapAccount()
    ctx = _EventHandlerCtx(
        evt_id="sickness",
        cp=CompetencePeriod(year=2026, month=2),
        payment_date=day,
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=day),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=zero,
        cumulative_taxed=zero,
        sickness=SicknessTerms(employed=(first, day)),
    )
    cash = Decimal(1780)
    acc = _EventAccumulator(zero, zero, cap, cap, absences=cash)
    room = None if pay is None else MonthRoom(pay, pay, 0, True, 0)
    monkeypatch.setattr(services, "changed_room", lambda *_: room)

    def check(
        *_: object, pay_left: bool | None, **_kw: object
    ) -> tuple[CalculationIssue, ...]:
        assert pay_left is left
        return ()

    monkeypatch.setattr(services, "month_issues", check)
    episode = SicknessEpisode("s", first, day)
    services._run_handlers(
        (episode,), ctx, ("test", EffectiveDateContext.from_period(2026, 2, day)), acc
    )
