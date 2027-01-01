"""Sickness handler boundaries, accounting lines and helper inputs."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock, call

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import (
    EventEffect,
    FringeThreshold,
    _EventHandlerCtx,
)
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.sickness import handlers
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.pay.insurer.rules import CalendarAdvance
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms

_FIRST, _NEXT = date(2026, 3, 9), date(2026, 3, 10)
_ZERO = Decimal(0)
_EPISODE = SicknessEpisode("sample", _FIRST, _NEXT)
_PAY = EpisodePay(
    (
        SickDaySegment(_FIRST, _FIRST, 1, SickDayKind.CARENZA, _ZERO, Decimal(1)),
        SickDaySegment(
            _NEXT, _NEXT, 2, SickDayKind.INDEMNIFIED, Decimal(".5"), Decimal(1)
        ),
    ),
    (Decimal(1), Decimal(2)),
    absence=Decimal(300),
    inps=Decimal(100),
    integration=Decimal(90),
    carenza=Decimal(80),
)


@pytest.fixture
def context() -> _EventHandlerCtx:
    """Set March policy resolution and a quota that assumes a working week.

    Returns:
        The event context for a two-segment episode.
    """
    return _EventHandlerCtx(
        evt_id="sample",
        cp=CompetencePeriod(year=2026, month=3),
        payment_date=_NEXT,
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=_NEXT),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=_ZERO,
        cumulative_taxed=_ZERO,
        sickness=SicknessTerms(
            employed=(_FIRST, _NEXT),
            quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26), week_assumed=True),
            category_holidays=frozenset({_NEXT}),
        ),
        calendar_advance=CalendarAdvance(),
    )


@pytest.mark.parametrize(
    ("episode", "employed", "field", "feature"),
    [
        (
            SicknessEpisode("visit", _FIRST, _FIRST, medical_visit_hours=Decimal(".5")),
            (_FIRST, _NEXT),
            "SicknessEpisode.medical_visit_hours",
            None,
        ),
        (_EPISODE, None, "SicknessEpisode", "sickness"),
        (
            _EPISODE,
            (date(2026, 4, 1), date(2026, 4, 30)),
            "SicknessEpisode",
            "sickness",
        ),
    ],
)
def test_span_rejects_an_appointment_or_a_run_that_cannot_pay(
    episode: SicknessEpisode,
    employed: tuple[date, date] | None,
    field: str,
    feature: str | None,
) -> None:
    """A visit and an episode outside the payable span have different fields."""
    with pytest.raises(InvalidInputError) as raised:
        handlers._span(episode, SicknessTerms(employed=employed))
    assert (raised.value.code, raised.value.field, raised.value.feature) == (
        "invalid_input",
        field,
        feature,
    )


def test_zero_is_not_an_absence_deduction(context: _EventHandlerCtx) -> None:
    """The item factory treats zero insurer pay as an earning, with two sick units."""
    item, account, kind = handlers._item("sample", _ZERO, Decimal(2), True, context)
    assert (item.quantity, item.amount, kind, account.value) == (
        Decimal(1),
        _ZERO,
        "sickness_inps_item",
        "cash_earnings",
    )


def test_postings_keep_pay_units_policies_and_ids(context: _EventHandlerCtx) -> None:
    """Three lost units, two indemnified, one waiting, and €17 allowance."""
    items, intents, deltas = handlers._postings(_PAY, context, Decimal(17))
    assert [(item.kind, item.amount, item.quantity) for item in items] == [
        ("absence_deduction", Decimal(300), Decimal(3)),
        ("sickness_inps_item", Decimal(100), Decimal(1)),
        ("sickness_item", Decimal(90), Decimal(1)),
        ("sickness_item", Decimal(80), Decimal(1)),
        ("sickness_item", Decimal(17), Decimal(1)),
    ]
    assert [getattr(item, "sick_days", None) for item in items] == [
        None,
        Decimal(2),
        Decimal(2),
        Decimal(1),
        _ZERO,
    ]
    assert [(i.entry_id, i.policy_decision_id) for i in intents] == [
        ("deduction_sample_abs", "it/indemnity/sickness"),
        ("cash_sample_inps", "it/indemnity/sickness_inps"),
        ("cash_sample_intg", "it/indemnity/sickness"),
        ("cash_sample_crnz", "it/indemnity/sickness"),
        ("cash_sample_daily_allowance", "it/indemnity/sickness"),
    ]
    # Employer taxable: -300 + 90 + 80 + 17 = -113; IRPEF also gets the 100 INPS.
    assert deltas == (Decimal(-113), _ZERO, Decimal(-13))


@dataclass(frozen=True)
class _Trial:
    """Minimal percentage inputs needed by the probation wiring."""

    on_trial: frozenset[date] = frozenset()


@pytest.mark.parametrize("with_rules", [True, False])
def test_percentages_forward_the_clause_index_and_date(
    context: _EventHandlerCtx, monkeypatch: pytest.MonkeyPatch, with_rules: bool
) -> None:
    """Retained shares and trial dates feed the percentages for the same days."""
    ccnl = load_ccnl("edilizia-pmi-confapi-aniem")
    clause = present(present(ccnl.work_rules).sickness_rules)
    owed = present(clause.owed) if with_rules else None
    rules = SickPayRules(load_sick_pay_rates(), True, clause) if with_rules else None
    original_absence = _Trial()
    insured = cast("InsuredTerms", SimpleNamespace(absence=original_absence))
    ctx = replace(context, insured=insured if with_rules else None)
    portions = [Decimal(".25"), Decimal(".75")]
    kept = Mock(side_effect=portions)
    post = Mock()
    probation = Mock(side_effect=[True, False])
    monkeypatch.setattr(handlers, "kept_share", kept)
    monkeypatch.setattr(handlers, "post_absence", post)
    monkeypatch.setattr(handlers, "in_probation", probation)
    effect = EventEffect()
    days = ((_FIRST, 1), (_NEXT, 2))
    handlers._post_percentages(effect, _EPISODE, SicknessTerms(rules=rules), days, ctx)
    assert kept.call_args_list == [
        call(_EPISODE, owed, 1, _FIRST),
        call(_EPISODE, owed, 2, _NEXT),
    ]
    assert probation.call_args_list == (
        [call(rules, _FIRST), call(rules, _NEXT)] if with_rules else []
    )
    absence = _Trial(frozenset({_FIRST})) if with_rules else None
    post.assert_called_once_with(
        effect,
        absence,
        "sickness",
        days,
        2,
        ctx,
        {_FIRST: portions[0], _NEXT: portions[1]},
    )


def test_handler_forwards_days_and_combines_extension_deltas(
    context: _EventHandlerCtx, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Waiting and indemnified units add; each extension delta stays on its axis."""
    work = present(load_ccnl("metalmeccanico-federmeccanica").work_rules)
    clause = present(work.sickness_rules)
    terms = replace(
        context.sickness,
        rules=SickPayRules(load_sick_pay_rates(), True, clause),
        holidays=load_national_holidays(),
    )
    context = replace(context, sickness=terms)
    legacy = Mock(return_value=None)
    decision = Mock()
    pay_for = Mock(return_value=_PAY)
    limited = Mock(return_value=_PAY)
    allowance = Mock(return_value=Decimal(17))
    postings = Mock(return_value=([], [], (Decimal(10), Decimal(20), Decimal(30))))
    holiday = Mock(return_value=None)
    for name, spy in {
        "episode_pay": pay_for,
        "with_short_deduction": limited,
        "hospital_daily_allowance": allowance,
        "holiday_category_issue": holiday,
        "legacy_section_issue": legacy,
        "_postings": postings,
        "carenza_adjustment": Mock(return_value=(Decimal(7), Decimal(".5"), decision)),
        "_treatment_deltas": Mock(return_value=(Decimal(2), Decimal(3), Decimal(5))),
    }.items():
        monkeypatch.setattr(handlers, name, spy)
    effect = handlers._handle_sickness_episode(_EPISODE, context)
    span = (_FIRST, _NEXT)
    legacy.assert_called_once_with(
        clause.holiday, terms.holidays, *span, None, "sickness"
    )
    pay_for.assert_called_once_with(
        _EPISODE, span, terms, room_pay=None, advance=context.calendar_advance
    )
    limited.assert_called_once_with(_PAY, _EPISODE, span, terms)
    holiday.assert_called_once_with("sickness", frozenset({_NEXT}), _PAY.segments)
    allowance.assert_called_once_with(_EPISODE, _PAY, terms)
    postings.assert_called_once_with(_PAY, context, Decimal(17))
    assert (effect.inps_delta, effect.tfr_delta, effect.irpef_delta) == (
        Decimal(12),
        Decimal(23),
        Decimal(35),
    )
    assert (effect.sick_units, effect.counted_units) == (Decimal(3), Decimal(3))
    assert [
        (i.item_id, i.amount, getattr(i, "sick_days", None)) for i in effect.items
    ] == [("sample_crnz_extension", Decimal(7), Decimal(".5"))]
    assert [(i.entry_id, i.amount) for i in effect.intents] == [
        ("cash_sample_crnz_extension", Decimal(7))
    ]
    assert effect.decisions[1] is decision
    assert any(
        (issue.capability, issue.code) == ("sickness", "sickness_week_days_assumed")
        for issue in effect.issues
    )
