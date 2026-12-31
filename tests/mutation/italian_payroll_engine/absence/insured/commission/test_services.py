"""The days away that hold no commissions, one condition at a time."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.commission import services
from italian_payroll_engine.absence.insured.commission.services import _holds
from italian_payroll_engine.absence.insured.maternity.base.rules import (
    maternity_daily_base,
)
from italian_payroll_engine.absence.insured.maternity.rules import top_up_of_category
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_commission_minimum_away_text as text,
)
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    context,
)
from tests.mutation.italian_payroll_engine.sickness.pay.test_episode_parts import (
    _terms as sickness_terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("commercio-confcommercio")

_COMMERCIO = "commercio-confcommercio"
_DAY = date(2026, 3, 2)


@pytest.mark.parametrize(
    ("kind", "rates", "own", "excluded", "base", "held"),
    [
        (SickDayKind.CARENZA, "0 1", None, False, None, True),
        (SickDayKind.CARENZA, "0 0", None, False, "70", False),
        (SickDayKind.INDEMNIFIED, "0.5 0.75", None, False, None, True),
        (SickDayKind.INDEMNIFIED, "0.5 0.5", None, False, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 0.5", None, False, "70", True),
        (SickDayKind.INDEMNIFIED, "0.5 0.75", "0.25", False, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 1", None, True, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 1", None, True, "70", True),
        (SickDayKind.BEYOND_COMPORTO, "0.5 0.5", None, False, None, False),
        (SickDayKind.BEYOND_COMPORTO, "0 0", None, False, "70", False),
        (SickDayKind.BEYOND_COMPORTO, "0.67 0.67", None, False, "70", True),
        (SickDayKind.FIXED_TERM_LIMIT, "0 0", None, False, "70", False),
    ],
)
def test_what_a_sick_day_holds(
    kind: SickDayKind,
    rates: str,
    own: str | None,
    excluded: bool,
    base: str | None,
    held: bool,
) -> None:
    """The employer pays a part of it, or INPS on a base."""
    inps, worker = (Decimal(rate) for rate in rates.split())
    segment = SickDaySegment(
        _DAY,
        _DAY,
        1,
        kind,
        inps,
        worker,
        ccnl_rate=None if own is None else Decimal(own),
    )
    stated = None if base is None else Decimal(base)

    assert _holds(segment, excluded=excluded, base=stated) is held


def test_the_waiting_days() -> None:
    """1,668.27 for a month of three unpaid waiting days."""
    text.test_the_unpaid_waiting_days_do_not_count_towards_the_minimum(_COMMERCIO)


@pytest.mark.parametrize(
    ("event", "minimum", "base"),
    [
        (text._LONG, "89.56", "1892.46"),
        (text._MATERNITY, "89.56", "1892.46"),
        (text._PATERNITY, "320.33", "1885.87"),
    ],
)
def test_the_days_without_commissions(event: object, minimum: str, base: str) -> None:
    """The days past the comporto and the five months, and the paternity."""
    text.test_the_days_paid_without_commissions_do_not_count(
        _COMMERCIO,
        event,  # type: ignore[arg-type]
        minimum,
        base,
    )


def test_the_injury() -> None:
    """INAIL alone from the 180th day."""
    text.test_the_injury_past_its_top_up_does_not_count(_COMMERCIO)


def test_a_leave_counts_from_its_stated_first_day() -> None:
    """The five months are over on 16 March 2026, whichever event the run has."""
    later = replace(
        text._MATERNITY,
        started_on=date(2026, 3, 1),
        first_day_of_leave=date(2025, 10, 16),
    )

    text.test_the_days_paid_without_commissions_do_not_count(
        _COMMERCIO, later, "89.56", "1892.46"
    )


def test_a_computable_insurer_base_keeps_the_commissions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The known monthly pay feeds both indemnities, not a fixed-pay fallback."""
    terms = present(context().insured)
    base = Mock(wraps=maternity_daily_base)
    monkeypatch.setattr(services, "maternity_daily_base", base)
    eligible = (
        replace(text._MATERNITY, maternity_base_pay=text._BASE),
        replace(text._PATERNITY, paternity_base_pay=text._BASE),
    )
    assert [tuple(services._insured_days(event, terms)) for event in eligible] == [
        (),
        (),
    ]
    assert [call.args for call in base.call_args_list] == [
        (text._BASE, terms.category, Decimal(12))
    ] * 2


@pytest.mark.parametrize("modelled", [True, False])
def test_maternity_days_start_after_the_last_top_up_day(
    monkeypatch: pytest.MonkeyPatch, *, modelled: bool
) -> None:
    """The five employer months end March 15; days 16 and 17 lose commission."""
    terms = present(context().insured)
    work = present(load_ccnl(_COMMERCIO).work_rules)
    selected = replace(terms, rules=work.insured_absence if modelled else None)
    first, last = date(2026, 3, 15), date(2026, 3, 17)
    since = date(2025, 10, 16)
    event = replace(
        text._MATERNITY, started_on=first, ended_on=last, first_day_of_leave=since
    )
    top_up = Mock(wraps=top_up_of_category)
    monkeypatch.setattr(services, "top_up_of_category", top_up)
    days = tuple(services._maternity_days(event, selected))
    top_up.assert_called_once_with(selected.rules, terms.category, since, first)
    assert days == (
        (date(2026, 3, 16), last) if modelled else (first, date(2026, 3, 16), last)
    )


@pytest.mark.parametrize("modelled", [True, False])
def test_injury_without_top_up_starts_after_waiting(
    monkeypatch: pytest.MonkeyPatch, *, modelled: bool
) -> None:
    """The March 2 injury has three waiting days, leaving March 6 and 7."""
    terms = present(context().insured)
    rules = present(present(load_ccnl(_COMMERCIO).work_rules).insured_absence)
    selected = replace(terms, rules=rules if modelled else None)
    injury = present(rules.injury)
    law_only = injury.model_copy(
        update={"integration_rate": None, "integration_bands": ()}
    )
    worker = Mock(return_value=law_only)
    monkeypatch.setattr(services, "worker_rules", worker)
    leave = WorkInjuryEvent(_DAY, date(2026, 3, 7))
    assert tuple(services._injury_days(leave, selected)) == (
        date(2026, 3, 6),
        date(2026, 3, 7),
    )
    if modelled:
        worker.assert_called_once_with(injury, selected, _DAY, 0)
    else:
        worker.assert_not_called()


@pytest.mark.parametrize("employer_excluded", [True, False])
def test_sick_pay_retains_a_stated_base_even_when_employer_pay_is_excluded(
    *, employer_excluded: bool
) -> None:
    """The stated INPS daily base of EUR 70 holds commissions on the last day."""
    next_day, last = date(2026, 3, 3), date(2026, 3, 4)
    carenza = SickDaySegment(
        _DAY, next_day, 1, SickDayKind.CARENZA, Decimal(0), Decimal(1)
    )
    paid = SickDaySegment(
        last, last, 3, SickDayKind.INDEMNIFIED, Decimal("0.5"), Decimal("0.5")
    )
    pay = EpisodePay((carenza, paid), (Decimal(2), Decimal(1)), inps_base=Decimal(70))
    assert tuple(services._unheld(pay, excluded=employer_excluded)) == (
        (_DAY, next_day) if employer_excluded else ()
    )


def test_episode_without_pay_is_carried_before_the_next_episode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The next episode sees the earlier one even though it posted nothing."""
    later = date(2026, 3, 6)
    first = SicknessEpisode("early", _DAY, _DAY)
    second = SicknessEpisode("late", later, later)
    original = replace(sickness_terms(excluded=True), apprentice=False)
    paid = SickDaySegment(later, later, 1, SickDayKind.CARENZA, Decimal(0), Decimal(1))
    pay = EpisodePay((paid,), (Decimal(1),))
    cure = Mock(side_effect=lambda terms, _episode: terms)
    monkeypatch.setattr(services, "cure_terms", cure)
    monkeypatch.setattr(
        services, "episode_span", Mock(side_effect=[(_DAY, _DAY), (later, later)])
    )
    monkeypatch.setattr(services, "episode_pay", Mock(side_effect=[None, pay]))
    assert tuple(services._sick_days((first, second), original)) == ()
    (held,) = cure.call_args_list[1].args[0].history.episodes
    assert (held.episode_id, held.ended_on, held.certified_until) == (
        "early",
        _DAY,
        _DAY,
    )


@pytest.mark.parametrize(
    ("regime", "covered"),
    [
        (RunKind.REGULAR, True),
        (RunKind.REGULAR, False),
        (RunKind.THIRTEENTH, True),
    ],
)
def test_commission_minimum_reads_only_the_regular_contract_scope(
    monkeypatch: pytest.MonkeyPatch, regime: RunKind, *, covered: bool
) -> None:
    """A regular covered paternity leave removes its working days; others do not."""
    ccnl = load_ccnl(_COMMERCIO)
    if not covered:
        ccnl = ccnl.model_copy(update={"work_rules": None})
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            run_kind=regime,
            contract=SimpleNamespace(ccnl=ccnl),
            request=SimpleNamespace(events=(text._PATERNITY,)),
        ),
    )
    avg = Mock(return_value=Decimal(500))
    monkeypatch.setattr(services, "monthly_commission", avg)
    monkeypatch.setattr(
        services, "insured_terms", Mock(return_value=present(context().insured))
    )
    sickness = Mock()
    monkeypatch.setattr(services, "sickness_terms", sickness)
    applies = regime is RunKind.REGULAR and covered
    assert services.days_without_commissions(ctx) == (
        frozenset(text._WEEK) if applies else frozenset()
    )
    sickness.assert_not_called()
    assert avg.call_count == int(applies)
