"""The running totals of the events of a month, added one effect at a time.

Each test feeds the accumulator two effects (or one) whose amounts are small
and distinct, so that a sum, an overwrite and a subtraction give other values.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.event.total.handlers import _EventAccumulator
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import CompetencePeriod, OvertimeEarning
from italian_payroll_engine.regime.room.rules import SubstituteRoom
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.working_time.tfr.rules import TfrShare
from italian_payroll_engine.working_time.types import OvertimeKind

_OVERTIME = OvertimeEvent(date(2026, 7, 6), Decimal(4))
_DECISION = CalculationDecision(
    capability="overtime",
    status=CalculationStatus.FINAL,
    reason_code="overtime_rate",
    rule="fixture/overtime",
    rule_version="1",
)


def _acc(cap_used: str = "0") -> _EventAccumulator:
    """Return an empty accumulator whose opening cap has ``cap_used`` used.

    Returns:
        The accumulator, with no effect added yet.
    """
    return _EventAccumulator(
        Decimal(0),
        Decimal(0),
        RegimeCapAccount(Decimal(cap_used)),
        RegimeCapAccount(Decimal(cap_used)),
    )


def test_the_room_left_is_less_the_pay_taxed_apart() -> None:
    """A renewal room of 1,000 less 300 taxed apart leaves 700; work time stays 500."""
    acc = _acc()
    acc.add(_OVERTIME, EventEffect(renewal_taxed=Decimal(300)))

    left = acc.room_left(
        SubstituteRoom(
            renewal=Decimal(1000), minimum=Decimal(0), work_time=Decimal(500)
        )
    )

    assert left is not None
    assert (left.renewal, left.work_time) == (Decimal(700), Decimal(500))


@pytest.mark.parametrize(
    "effect",
    [
        EventEffect(decisions=[_DECISION]),
        EventEffect(
            intents=[
                PostingIntent(
                    entry_id="cash_o1",
                    source_item_id="o1",
                    pay_item_kind="overtime_earning",
                    account=AccountKind.CASH_EARNINGS,
                    amount=Decimal(10),
                )
            ]
        ),
    ],
)
def test_a_decision_or_a_posting_executes_the_feature_of_the_event(
    effect: EventEffect,
) -> None:
    """Overtime is the feature of its event: a decision or a posting alone counts."""
    acc = _acc()
    acc.add(_OVERTIME, effect)

    assert acc.totals().executed_features == frozenset({"overtime"})


def test_an_effect_with_nothing_posted_executes_no_feature() -> None:
    """Without a decision and with no non-zero posting, no feature is executed."""
    acc = _acc()
    acc.add(_OVERTIME, EventEffect(figurative_pay=Decimal(5)))

    assert acc.totals().executed_features == frozenset()


def test_the_counts_and_the_amounts_of_the_events_add_up() -> None:
    """Two events: 3 and 2 sick units, 5 and 7 figurative, 4 and 6 apart IRPEF.

    The sick units are 5, the figurative pay 12, the IRPEF apart 10, the paid
    sick gap 2 and 3 makes 5, the insurer's holidays 3 and 5 make 8, and the
    TFR lost outside the base 4 and 1 makes 5.
    """
    acc = _acc()
    acc.add(
        _OVERTIME,
        EventEffect(
            sick_units=Decimal(3),
            figurative_pay=Decimal(5),
            separate_irpef_delta=Decimal(4),
            paid_sick_gap=Decimal(2),
            insurer_ferie=Decimal(3),
            tfr_only_lost=Decimal(4),
        ),
    )
    acc.add(
        _OVERTIME,
        EventEffect(
            sick_units=Decimal(2),
            figurative_pay=Decimal(7),
            separate_irpef_delta=Decimal(6),
            paid_sick_gap=Decimal(3),
            insurer_ferie=Decimal(5),
            tfr_only_lost=Decimal(1),
        ),
    )
    totals = acc.totals()

    assert acc.sick_units == Decimal(5)
    assert totals.figurative_pay == Decimal(12)
    assert totals.separate_irpef_base == Decimal(10)
    assert totals.paid_sick_gap == Decimal(5)
    assert totals.insurer_ferie == Decimal(8)
    assert totals.tfr_only_lost == Decimal(5)


def test_the_work_tfr_of_the_events_adds_up() -> None:
    """Included pay of 2 and 3 is 5; the pay not read, 1, stays apart."""
    acc = _acc()
    acc.add(
        _OVERTIME,
        EventEffect(work_tfr=TfrShare(included=Decimal(2), not_read=Decimal(1))),
    )
    acc.add(_OVERTIME, EventEffect(work_tfr=TfrShare(included=Decimal(3))))

    assert acc.work_tfr == TfrShare(included=Decimal(5), not_read=Decimal(1))


def test_the_work_time_cap_used_is_what_the_events_used_beyond_the_opening() -> None:
    """An opening cap of 100 used and 30 more in the run: 30 is used in the run."""
    acc = _acc(cap_used="100")
    acc.add(_OVERTIME, EventEffect(regime_cap_used=Decimal(30)))

    assert acc.totals().work_time_cap_used == Decimal(30)


_SICK = SicknessEpisode("sick", date(2026, 7, 1), date(2026, 7, 3))


@pytest.mark.parametrize(
    ("episode", "listed"),
    [(None, None), (_SICK, (_SICK,))],
)
def test_the_sickness_episodes_are_listed_only_when_one_was_recorded(
    episode: SicknessEpisode | None, listed: tuple[SicknessEpisode, ...] | None
) -> None:
    """A month with no recorded sickness lists none; one with it lists it."""
    acc = _acc()
    acc.add(_OVERTIME, EventEffect(sickness_episode=episode))

    assert acc.totals().sickness_episodes == listed


def test_unbanked_supplementary_hours_are_paid_when_the_work_is_paid() -> None:
    """Four supplementary hours with a first item of 1.00 euro are paid hours.

    Only a first item above zero is the work pay, so the four hours count.
    """
    event = OvertimeEvent(date(2026, 7, 6), Decimal(4), kind=OvertimeKind.SUPPLEMENTARY)
    item = OvertimeEarning(
        item_id="o1",
        competence_period=CompetencePeriod(year=2026, month=7),
        payment_date=date(2026, 7, 31),
        quantity=Decimal(4),
        amount=Decimal("1.00"),
        hours=Decimal(4),
    )
    acc = _acc()
    acc.add(event, EventEffect(items=[item]))

    assert acc.totals().paid_supplementary_hours == Decimal(4)
