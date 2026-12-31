"""Fiavet signed 2019 arts. 169-171, p. 66: annual pool and unpaid extensions."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode, WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


def test_injury_uses_the_last_day_of_the_shared_annual_pool() -> None:
    """179 sick days plus one injury day: the July sick day loses its carenza."""
    zero = PeriodState.zero()
    earlier = SicknessEpisode("earlier", date(2026, 1, 1), date(2026, 6, 28))
    opening = replace(
        zero,
        accrual=replace(
            zero.accrual,
            sickness_episodes=(earlier,),
            sickness_known_from=earlier.started_on,
        ),
    )
    injured = date(2026, 7, 3)
    sick = date(2026, 7, 6)
    current = SicknessEpisode("july", sick, sick)
    within = run("regular", 7, ccnl=_AGREEMENT, events=(current,), opening=opening)
    beyond = run(
        "regular",
        7,
        ccnl=_AGREEMENT,
        events=(WorkInjuryEvent(injured, injured), current),
        opening=opening,
    )
    assert any(
        e.started_on == injured for e in beyond.closing_state.accrual.sickness_episodes
    )
    # The first sickness day would be paid at EUR 1640.69 / 26 = EUR 63.10.
    (paid,) = [d for d in within.decisions if d.capability == "sickness"]
    (unpaid,) = [d for d in beyond.decisions if d.capability == "sickness"]
    assert paid.amount == Decimal("63.10")
    assert unpaid.amount == 0


@pytest.mark.parametrize(
    "reason",
    ["post_comporto_leave", "oncological_post_comporto_leave"],
    ids=["ordinary", "oncological"],
)
def test_approved_unpaid_extension_suspends_pay_and_ratei(reason: str) -> None:
    """The approved March extension costs EUR 1640.69 wages and two twelfths."""
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(176),
        end_date=date(2026, 3, 31),
        working_days=22,
        reason=reason,
        no_pay_due=True,
    )
    regular = run("regular", 3, ccnl=_AGREEMENT)
    unpaid = run("regular", 3, ccnl=_AGREEMENT, events=(leave,))
    assert unpaid.unpaid_absence_deduction == Decimal("1640.69")
    assert [m.months for m in unpaid.extra_months] == [
        m.months - 1 for m in regular.extra_months
    ]
