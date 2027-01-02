"""The running totals of the events of a month, added one effect at a time.

Each test feeds the accumulator two effects (or one) whose amounts are small
and distinct, so that a sum, an overwrite and a subtraction give other values.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.event.total.handlers import _EventAccumulator
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import CompetencePeriod, OvertimeEarning
from italian_payroll_engine.regime.room.rules import SubstituteRoom
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from italian_payroll_engine.variable_pay.arrears.models import ApartArrears
from italian_payroll_engine.variable_pay.inputs import BonusEvent, FringeEvent
from italian_payroll_engine.working_time.inputs import NightShiftEvent, OvertimeEvent
from italian_payroll_engine.working_time.tfr.rules import TfrShare
from italian_payroll_engine.working_time.types import OvertimeKind

_OVERTIME = OvertimeEvent(date(2026, 7, 6), Decimal(4))
_RENEWAL = BonusEvent(
    date(2026, 7, 6),
    Decimal(300),
    kind="contract_renewal",
    agreement_signed_on=date(2025, 1, 1),
)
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
    """Renewal leaves 1,000 - 300; only this run's 30 reduces work room of 500."""
    acc = _acc(cap_used="100")
    acc.add(_RENEWAL, EventEffect(renewal_taxed=Decimal(300)))
    acc.add(
        NightShiftEvent(date(2026, 7, 7), supplement_amount=Decimal(30)),
        EventEffect(regime_cap_used=Decimal(30)),
    )

    left = acc.room_left(
        SubstituteRoom(
            renewal=Decimal(1000), minimum=Decimal(40), work_time=Decimal(500)
        )
    )

    assert left == SubstituteRoom(
        renewal=Decimal(700), minimum=Decimal(40), work_time=Decimal(470)
    )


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
    """Included pay of 2 and 3 is 5; the excluded 1 yields a nonblocking notice."""
    acc = _acc()
    acc.add(
        _OVERTIME,
        EventEffect(work_tfr=TfrShare(included=Decimal(2), not_read=Decimal(1))),
    )
    acc.add(_OVERTIME, EventEffect(work_tfr=TfrShare(included=Decimal(3))))

    assert acc.work_tfr == TfrShare(included=Decimal(5), not_read=Decimal(1))
    (notice,) = acc.totals().issues
    assert notice.code == "supplement_tfr_not_read"
    assert not notice.blocks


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


def test_ordinary_and_substitute_bases_add_up_separately() -> None:
    """Three TFR-relevant bonuses: 5 ordinary and 7 + 11 taxed as PdR."""
    acc = _acc()
    ordinary = BonusEvent(date(2026, 7, 6), Decimal(5), tfr_relevant=True)
    acc.add(
        ordinary,
        EventEffect(
            inps_delta=Decimal(5), tfr_delta=Decimal(5), irpef_delta=Decimal(5)
        ),
    )
    for day, amount in [(7, Decimal(7)), (8, Decimal(11))]:
        acc.add(
            BonusEvent(
                date(2026, 7, day), amount, kind="productivity_bonus", tfr_relevant=True
            ),
            EventEffect(inps_delta=amount, tfr_delta=amount, substitute_delta=amount),
        )

    totals = acc.totals()
    assert totals.inps_base == Decimal(23)
    assert totals.tfr_base == Decimal(23)
    assert totals.irpef_base == Decimal(5)
    assert totals.substitute_base == Decimal(18)


def test_arrears_keep_their_combined_inps_base_and_order() -> None:
    """Separate arrears of 5 and 7 add 12 to that base and retain both records."""
    acc = _acc()
    decision = CalculationDecision(
        capability="contract_renewal_arrears",
        status=CalculationStatus.FINAL,
        reason_code="prior_year_arrears",
        rule="fixture/arrears",
        rule_version="1",
    )
    rate = Decimal("0.23")
    first = ApartArrears("a1", Decimal(5), rate, Decimal(0), "arrears", decision)
    second = ApartArrears("a2", Decimal(7), rate, Decimal(0), "arrears", decision)
    for day, arrears in [(6, first), (7, second)]:
        event = ArrearsEvent(
            date(2026, 7, day),
            arrears.gross,
            separate_tax_rate=rate,
            on_termination=True,
        )
        acc.add(
            event,
            EventEffect(
                inps_delta=arrears.gross,
                apart_inps_delta=arrears.gross,
                apart_arrears=(arrears,),
            ),
        )

    totals = acc.totals()
    assert totals.apart_inps_base == Decimal(12)
    assert totals.apart_arrears == (first, second)


def test_fringe_totals_exclude_opening_balances() -> None:
    """After 1,100 already taxed, benefits of 5 and 7 each add their full value."""
    acc = _acc()
    acc.cumulative_fringe = acc.cumulative_taxed = Decimal(1100)
    for day, value, ytd in [(6, 5, 1105), (7, 7, 1112)]:
        amount = Decimal(value)
        acc.add(
            FringeEvent(date(2026, 7, day), amount),
            EventEffect(
                inps_delta=amount,
                irpef_delta=amount,
                fringe_value=amount,
                fringe_inps=amount,
                fringe_irpef=amount,
                new_cumulative_fringe=Decimal(ytd),
                new_cumulative_taxed=Decimal(ytd),
            ),
        )

    totals = acc.totals()
    assert totals.fringe_value == Decimal(12)
    assert totals.fringe_inps == Decimal(12)
    assert totals.fringe_irpef == Decimal(12)


def test_fringe_balances_carry_forward_until_an_effect_updates_them() -> None:
    """A benefit of 5 updates 1,100 to 1,105; an overtime effect has no update."""
    acc = _acc()
    acc.cumulative_fringe = acc.cumulative_taxed = Decimal(1100)
    acc.add(
        FringeEvent(date(2026, 7, 5), Decimal(5)),
        EventEffect(
            new_cumulative_fringe=Decimal(1105), new_cumulative_taxed=Decimal(1105)
        ),
    )
    acc.add(_OVERTIME, EventEffect())

    assert acc.cumulative_fringe == Decimal(1105)
    assert acc.cumulative_taxed == Decimal(1105)


def test_sickness_accumulates_counted_units_deductions_and_insurer_ratei() -> None:
    """Two episodes count 3 + 2 units, deduct 9 + 6, and leave 2 + 3 ratei."""
    acc = _acc()
    for key, start, end, units, deducted, ratei in [
        ("a", 1, 3, 3, 9, 2),
        ("b", 8, 9, 2, 6, 3),
    ]:
        event = SicknessEpisode(key, date(2026, 7, start), date(2026, 7, end))
        acc.add(
            event,
            EventEffect(
                counted_units=Decimal(units),
                insurer_ratei=Decimal(ratei),
                cover=DayCover.INSURER,
                intents=[
                    PostingIntent(
                        entry_id=f"cash_{key}",
                        source_item_id=key,
                        pay_item_kind="absence_deduction",
                        account=AccountKind.EMPLOYEE_DEDUCTIONS,
                        amount=Decimal(deducted),
                    )
                ],
            ),
        )

    assert acc.counted_units == Decimal(5)
    assert acc.absences == Decimal(15)
    assert acc.totals().insurer_ratei == Decimal(5)


def test_uncapped_substitute_totals_keep_renewals_and_nurse_overtime_distinct() -> None:
    """The renewal contributes 300; nurse overtime of 20 less 2 taxes 18."""
    acc = _acc()
    acc.add(_RENEWAL, EventEffect(renewal_taxed=Decimal(300)))
    acc.add(
        _OVERTIME,
        EventEffect(nurse_overtime_gross=Decimal(20), nurse_overtime_taxed=Decimal(18)),
    )

    totals = acc.totals()
    assert totals.renewal_taxed == Decimal(300)
    assert totals.nurse_overtime_gross == Decimal(20)
    assert totals.nurse_overtime_taxed == Decimal(18)


@pytest.mark.parametrize(
    ("cover", "status", "blocks", "expected"),
    [
        (None, CalculationStatus.PROVISIONAL, False, ()),
        (DayCover.EMPLOYER, CalculationStatus.PROVISIONAL, False, (DayCover.EMPLOYER,)),
        (DayCover.EMPLOYER, CalculationStatus.INCOMPLETE, True, ()),
        (DayCover.INSURER, CalculationStatus.INCOMPLETE, True, (DayCover.INSURER,)),
    ],
)
def test_only_settled_or_insured_day_cover_is_reported(
    cover: DayCover | None,
    status: CalculationStatus,
    *,
    blocks: bool,
    expected: tuple[DayCover, ...],
) -> None:
    """A notice leaves the payer known; a blocker leaves only insurer cover known."""
    issue = CalculationIssue(
        code="sickness_pay_unconfirmed",
        message="The sickness payment needs additional information.",
        status=status,
        cause=IssueCause.CONDITION,
        blocks=blocks,
    )
    acc = _acc()
    acc.add(_SICK, EventEffect(cover=cover, issues=[issue]))

    assert acc.totals().covers == expected


def test_totals_report_distinct_limitations_from_all_events() -> None:
    """A path taken by both events appears only once alongside the other path."""
    acc = _acc()
    acc.add(_OVERTIME, EventEffect(limitations=("test_agreement/part_time_variant",)))
    acc.add(
        NightShiftEvent(date(2026, 7, 7), supplement_amount=Decimal(2)),
        EventEffect(
            limitations=("test_agreement/part_time_variant", "test_agreement/midpoint")
        ),
    )

    assert acc.totals().limitations == frozenset({
        "test_agreement/part_time_variant",
        "test_agreement/midpoint",
    })


def test_what_absences_take_is_apart_from_what_arrears_add() -> None:
    """TFR pay: -30 and -12 lost, +7 earned; arrears of 90 and a recovery of 20.

    The lost pay is 42 and the arrears are 70; the base holds the sum, 35.
    """
    acc = _acc()
    arrears = ArrearsEvent(date(2026, 7, 6), Decimal(90))
    for event, delta in (
        (_OVERTIME, -30),
        (_OVERTIME, 7),
        (arrears, 90),
        (_OVERTIME, -12),
        (arrears, -20),
    ):
        acc.add(event, EventEffect(tfr_delta=Decimal(delta)))

    totals = acc.totals()

    assert (totals.tfr_lost, totals.tfr_arrears) == (Decimal(42), Decimal(70))
    assert totals.tfr_base == Decimal(35)
