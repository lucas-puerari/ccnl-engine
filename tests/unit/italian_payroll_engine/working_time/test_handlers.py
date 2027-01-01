"""Work-time regime cap account: validation, availability and the plafond invariant."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.decision.rules import left_out_decision
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    BonusEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.event.handlers import (
    EventEffect,
    FringeThreshold,
    _EventHandlerCtx,
)
from italian_payroll_engine.event.standard.handlers import (
    _make_standard_event_intent,
    _standard_event_item,
)
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import (
    CompetencePeriod,
    NightHolidayShiftEarning,
)
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.treatment.models import EventTreatment
from italian_payroll_engine.period.services import (
    bundled_policies,
)
from italian_payroll_engine.regime.eligibility.rules import RegimeFacts
from italian_payroll_engine.regime.models import EmployerActivity, EmploymentSector
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.working_time import handlers
from italian_payroll_engine.working_time.handlers import (
    _handle_absence,
    _handle_standard,
    _hours_apart,
    _pdr_ceiling_exceeded,
    _tfr_delta,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.hourly.services import hourly_terms
from italian_payroll_engine.working_time.inputs import HolidayWorkKind
from italian_payroll_engine.working_time.results import WorkResolution
from italian_payroll_engine.working_time.tfr.rules import TfrShare
from tests.unit.italian_payroll_engine.working_time.category.builders import (
    LATERIZI,
    SUNDAY,
    WEEKDAY,
    context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms

_YEAR = 2026
_CAP = Decimal(1_500)


class TestRegimeCapAccount:
    """The account holds a non-negative used amount."""

    def test_zero_by_default(self) -> None:
        """A new tax year starts with nothing used."""
        assert PeriodState.zero().cash.work_time_regime.used == Decimal(0)

    def test_negative_used_is_rejected(self) -> None:
        """A negative used amount cannot be represented."""
        with pytest.raises(ValueError, match="must be >= 0"):
            RegimeCapAccount(used=Decimal("-0.01"))

    @pytest.mark.parametrize(
        ("used", "available"),
        [
            (Decimal(0), _CAP),
            (Decimal(1_000), Decimal(500)),
            (_CAP, Decimal(0)),
            (Decimal(2_000), Decimal(0)),
        ],
    )
    def test_available_is_never_negative(
        self, used: Decimal, available: Decimal
    ) -> None:
        """What is left of the cap is ``cap - used``, floored at zero."""
        assert RegimeCapAccount(used).available(_CAP) == available


def _bonus(kind: str, amount: str = "1000.00") -> BonusEvent:
    return BonusEvent(date(_YEAR, 3, 10), Decimal(amount), kind=kind)  # type: ignore[arg-type]


def _ctx() -> _EventHandlerCtx:
    day = date(_YEAR, 3, 10)
    return _EventHandlerCtx(
        evt_id="sample",
        cp=CompetencePeriod(year=_YEAR, month=3),
        payment_date=day,
        resolver=bundled_policies(),
        context=PolicyContext(year=_YEAR, as_of=day),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), _YEAR, "sample", "2"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
    )


@pytest.mark.parametrize("mode", ["absence", "support"])
def test_handle_standard_keeps_adjustments(
    mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Keep the 7 TFR-only loss and the limitation; a 50 award can be INPS-free."""
    ctx = _ctx()
    if mode == "support":
        result = _handle_standard(
            BonusEvent(
                ctx.payment_date,
                Decimal(50),
                kind="bilateral_income_support",
                support_contributions_due=False,
            ),
            ctx,
        )
        assert (result.inps_delta, result.irpef_delta, result.tfr_delta) == (
            Decimal(0),
            Decimal(50),
            Decimal(0),
        )
        assert [item.amount for item in result.items] == [Decimal(50)]
        return
    event = AbsenceEvent(ctx.payment_date, Decimal(2))
    priced = replace(event, hourly_rate=Decimal(10))
    resolve = Mock(return_value=WorkResolution(priced, limitations=("sample_limit",)))
    monkeypatch.setattr(handlers, "resolve_worked_event", resolve)
    lost = Mock(return_value=Decimal(7))
    monkeypatch.setattr(handlers, "tfr_only_deducted", lost)
    result = _handle_standard(event, ctx)
    lost.assert_called_once_with(event, priced, ctx.hourly)
    assert (result.inps_delta, result.tfr_only_lost, result.limitations) == (
        Decimal(-20),
        Decimal(7),
        ("sample_limit",),
    )
    assert [item.amount for item in result.items] == [Decimal(20)]


@pytest.mark.parametrize("mode", ["holiday", "zero", "bonus"])
def test_hours_apart_posts_ordinary_pay(
    mode: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The 40 is separate from the 12 premium, with ordinary withholding."""
    ctx = _ctx()
    event = HolidayWorkEvent(ctx.payment_date, supplement_amount=Decimal(12))
    treatment = EventTreatment(inps=True, tfr=False, irpef=True)
    target = _bonus("bonus") if mode == "bonus" else event
    make_item = Mock(wraps=_standard_event_item)
    make_intent = Mock(wraps=_make_standard_event_intent)
    monkeypatch.setattr(handlers, "_standard_event_item", make_item)
    monkeypatch.setattr(handlers, "_make_standard_event_intent", make_intent)
    effect = _hours_apart(target, Decimal(0 if mode == "zero" else 40), ctx, treatment)
    if mode != "holiday":
        assert effect == EventEffect()
        make_item.assert_not_called()
        make_intent.assert_not_called()
        return
    assert isinstance(make_item.call_args.args[0], HolidayWorkEvent)
    assert make_item.call_args.args[0].event_date == event.event_date
    assert make_intent.call_args.args[0] == make_item.call_args.args[0]
    (item,) = effect.items
    assert item == NightHolidayShiftEarning(
        item_id="sample_hours",
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(1),
        amount=Decimal(40),
    )
    assert effect.intents == [
        PostingIntent(
            entry_id="cash_sample_hours",
            source_item_id="sample_hours",
            pay_item_kind="night_holiday_shift_earning",
            account=AccountKind.CASH_EARNINGS,
            amount=Decimal(40),
            policy_decision_id="it/earning/supplement",
        )
    ]
    assert (effect.inps_delta, effect.irpef_delta, effect.substitute_delta) == (
        Decimal(40),
        Decimal(40),
        Decimal(0),
    )


@pytest.mark.parametrize("tfs", [False, True])
def test_tfr_delta_uses_bonus_terms_only_for_tfr(tfs: bool) -> None:
    """The CCNL includes the whole 75, not just the 3 from pay-item policy."""
    hourly = HourlyTerms(ccnl=load_ccnl("logistica-trasporto-confetra"), tfs=tfs)
    ctx = replace(_ctx(), hourly=hourly)
    amount, notices = _tfr_delta(_bonus("productivity_bonus", "75"), Decimal(3), ctx)
    assert amount == Decimal(3 if tfs else 75)
    assert [notice.code for notice in notices] == (
        [] if tfs else ["second_level_bonus_tfr_unstated"]
    )


@pytest.mark.parametrize(
    ("kind", "substitute", "income", "ceiling", "expected"),
    [
        ("productivity_bonus", True, 80_000, 80_000, False),
        ("productivity_bonus", True, 80_001, 80_000, True),
        ("productivity_bonus", True, None, 80_000, True),
        ("productivity_bonus", False, None, 80_000, False),
        ("contract_renewal", True, None, 80_000, False),
        ("productivity_bonus", True, None, None, False),
    ],
)
def test_pdr_ceiling_only_applies_to_substitute_pdr(
    kind: str,
    substitute: bool,
    income: int | None,
    ceiling: int | None,
    expected: bool,
) -> None:
    """The boundary is inclusive and unknown income fails closed only for PdR."""
    ctx = replace(
        _ctx(),
        pdr_income_ceiling=None if ceiling is None else Decimal(ceiling),
        worker_facts=RegimeFacts(
            prior_income=None if income is None else Decimal(income)
        ),
    )
    treatment = EventTreatment(
        inps=True, tfr=False, irpef=not substitute, substitute=substitute
    )
    assert _pdr_ceiling_exceeded(_bonus(kind), treatment, ctx) is expected


@pytest.mark.parametrize(
    ("income", "substitute", "ordinary"),
    [(30_000, "1000.00", "0"), (None, "0", "1000.00"), (80_001, "0", "1000.00")],
)
def test_the_pdr_goes_to_the_substitute_tax_only_within_the_income_ceiling(
    income: int | None, substitute: str, ordinary: str
) -> None:
    """Above it, or unknown, the premium is ordinary income; INPS is unchanged."""
    facts = RegimeFacts(prior_income=None if income is None else Decimal(income))
    ctx = replace(_ctx(), pdr_income_ceiling=Decimal(80_000), worker_facts=facts)

    effect = _handle_standard(_bonus("productivity_bonus"), ctx)

    assert effect.substitute_delta == Decimal(substitute)
    assert effect.irpef_delta == Decimal(ordinary)
    assert effect.separate_irpef_delta == Decimal(ordinary)
    assert effect.inps_delta == Decimal("1000.00")


@pytest.mark.parametrize(("kind", "separate"), [("bonus", 50), ("commission", 0)])
def test_a_bonus_is_withheld_separately_but_a_commission_is_pay_of_the_period(
    kind: str, separate: int
) -> None:
    """Both earn 50 of taxable pay; only the premium is withheld apart."""
    effect = _handle_standard(_bonus(kind, "50"), _ctx())

    assert effect.irpef_delta == Decimal(50)
    assert effect.separate_irpef_delta == Decimal(separate)


def test_holiday_hours_remain_ordinary_when_the_premium_has_substitute_tax() -> None:
    """Laterizi art. 67: 2 x (1895.11 / 174) = 21.78, plus 50% = 10.89.

    Both parts enter INPS. Only the premium attracts the 15% substitute tax
    under L. 199/2025 art. 1 cc. 10-11, rounded from 1.6335 to 1.63.
    """
    event = HolidayWorkEvent(
        SUNDAY, hours=Decimal(2), kind=HolidayWorkKind.NIGHT_HOLIDAY
    )
    run = context(LATERIZI, "D", event, category=WorkerCategory.OPERAIO)
    ctx = replace(
        _ctx(),
        hourly=hourly_terms(run),
        work_time_regime=load_variable_pay_rules(_YEAR).notte_festivi_turni,
        worker_facts=RegimeFacts(
            prior_income=Decimal(20_000),
            sector=EmploymentSector.PRIVATE,
            activity=EmployerActivity.OTHER,
        ),
    )

    effect = _handle_standard(event, ctx)

    assert [item.amount for item in effect.items] == [
        Decimal("10.89"),
        Decimal("21.78"),
    ]
    assert effect.inps_delta == Decimal("32.67")
    assert effect.irpef_delta == Decimal("21.78")
    assert effect.separate_irpef_delta == Decimal(0)
    assert [
        (intent.amount, intent.policy_decision_id)
        for intent in effect.intents
        if intent.account is AccountKind.SUBSTITUTE_TAX
    ] == [(Decimal("1.63"), "it/earning/supplement")]


def test_tourism_night_credit_includes_the_hour_as_well_as_the_premium() -> None:
    """Federalberghi level 4: 1660.69 / 172, plus 25% (art. 216) rounded to 2.41.

    L. 199/2025 art. 1 c. 18 credits 15% of (9.6552 + 2.41), or 1.81.
    """
    event = NightShiftEvent(WEEKDAY, hours=Decimal(1))
    run = context("turismo-federalberghi", "4", event)
    ctx = replace(
        _ctx(),
        hourly=hourly_terms(run),
        worker_facts=RegimeFacts(
            prior_income=Decimal(20_000),
            activity=EmployerActivity.TOURISM,
            sector=EmploymentSector.PRIVATE,
            special_supplement=True,
        ),
    )

    effect = _handle_standard(event, ctx)

    assert [
        intent.amount
        for intent in effect.intents
        if intent.account is AccountKind.CREDITS
    ] == [Decimal("1.81")]


@pytest.mark.parametrize(("tfs", "not_read"), [(False, 25), (True, 0)])
def test_only_tfr_tracks_overtime_under_an_unread_tfr_clause(
    *, tfs: bool, not_read: int
) -> None:
    """Without a TFR clause, track 2 x 10 x 1.25 as unread, but not under TFS."""
    ctx = replace(
        _ctx(), hourly=HourlyTerms(ccnl=load_ccnl("funzioni-centrali-aran"), tfs=tfs)
    )
    event = OvertimeEvent(ctx.payment_date, Decimal(2), Decimal(10), Decimal("1.25"))

    effect = _handle_standard(event, ctx)

    assert effect.work_tfr == TfrShare(not_read=Decimal(not_read))
    assert effect.tfr_delta == Decimal(0)


def test_suspension_after_leave_deducts_cash_without_reducing_tfr() -> None:
    """Autoscuole art. 23 A c. 11 preserves TFR even when the pay is suspended."""
    ctx = replace(_ctx(), hourly=HourlyTerms(ccnl=load_ccnl("autoscuole-unasca")))
    event = AbsenceEvent(
        ctx.payment_date,
        Decimal(2),
        hourly_rate=Decimal(10),
        reason="suspension_after_leave",
    )

    effect = _handle_standard(event, ctx)

    assert effect.inps_delta == Decimal(-20)
    assert effect.tfr_delta == Decimal(0)


def test_unpaid_month_removes_board_from_tfr_but_not_from_cash_deduction() -> None:
    """Domestic work arts. 19 and 41: lose 1000 of cash and 100 of board for TFR."""
    found = MonthDeduction(Decimal(1000), True, Decimal(1000), 0, in_kind=Decimal(100))
    hourly = HourlyTerms(ccnl=load_ccnl("lavoro-domestico-convivente"), deduction=found)
    ctx = replace(_ctx(), hourly=hourly)
    event = AbsenceEvent(
        date(_YEAR, 3, 1), Decimal(100), end_date=date(_YEAR, 3, 31), no_pay_due=True
    )

    effect = _handle_standard(event, ctx)

    assert [item.amount for item in effect.items] == [Decimal(1000)]
    assert effect.tfr_delta == Decimal(-1100)


def test_an_absence_in_a_week_of_insured_leave_is_left_out() -> None:
    """The week is settled by the insured leave: only the decision remains."""
    event = AbsenceEvent(date(_YEAR, 3, 10), Decimal(8))
    insured = cast("InsuredTerms", SimpleNamespace(week=object()))
    ctx = replace(_ctx(), insured=insured)

    effect = _handle_absence(event, ctx)

    assert effect.decisions == [left_out_decision(event, ctx.hourly)]
    assert effect.items == []
    assert effect.inps_delta == Decimal(0)


def test_an_absence_of_a_month_already_deducted_takes_nothing() -> None:
    """The other suspensions left no pay: one decision at zero."""
    found = MonthDeduction(Decimal(0), True, Decimal(2400), 0)
    ctx = replace(_ctx(), hourly=HourlyTerms(deduction=found))

    effect = _handle_absence(AbsenceEvent(date(_YEAR, 3, 10), Decimal(8)), ctx)

    (decision,) = effect.decisions
    assert (decision.capability, decision.amount) == ("absence", Decimal(0))
    assert effect.items == []
