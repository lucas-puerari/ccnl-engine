"""Igiene ambientale art. 43 G: deductions on the short sickness events.

35 EUR from the 6th short event of the year (the 5th past 13 days of the
earlier ones), 45 EUR from the 9th, the days counted twice towards the
comporto from the 12th; never from the INPS indemnity; part time in
proportion.  The employer applies them with an option; without a choice
they are not applied and a short event has a notice.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import (
    WeeklyHours,
)
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.short.models import (
    ShortDeductionBand,
    ShortSicknessAllowance,
    ShortSicknessDeductions,
)
from italian_payroll_engine.sickness.short.rules import (
    _for_hours,
    applied_rules,
    doubled_days,
    short_notice,
    short_rank,
    with_short_deduction,
)
from italian_payroll_engine.sickness.term.rules import SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.integration.models import SicknessRules


def _load() -> tuple[SicknessRules, ShortSicknessDeductions]:
    rules = load_ccnl("igiene-ambientale-utilitalia").work_rules
    assert rules is not None
    sickness = rules.sickness_rules
    assert sickness is not None
    spec = sickness.short_absence_deductions
    assert spec is not None
    return sickness, spec


_SICKNESS, _SPEC = _load()
_START = date(2026, 1, 5)
_D = Decimal


def _short(n: int, days: int = 2, relapse_of: str | None = None) -> SicknessEpisode:
    first = _START + timedelta(days=10 * n)
    return SicknessEpisode(
        f"e{n}", first, first + timedelta(days=days - 1), relapse_of=relapse_of
    )


def _old(last: date) -> SicknessEpisode:
    """Return an episode begun in December 2025.

    Returns:
        The episode, to ``last``.
    """
    return SicknessEpisode("old", date(2025, 12, 20), last)


_LAST = date(2026, 12, 31)


def _earlier(count: int, days: int = 2) -> tuple[SicknessEpisode, ...]:
    return tuple(_short(n, days) for n in range(count))


@pytest.mark.parametrize(
    ("rank", "days", "amount"),
    [
        (4, 30, "0"),
        (5, 13, "0"),
        (5, 14, "35.00"),
        (6, 0, "35.00"),
        (8, 0, "35.00"),
        (9, 0, "45.00"),
        (12, 0, "45.00"),
    ],
)
def test_the_amount_by_rank(rank: int, days: int, amount: str) -> None:
    """35 from the 6th (the 5th past 13 days), 45 from the 9th."""
    assert _SPEC.amount(rank, days) == Decimal(amount)


def test_the_rank_counts_the_short_events_of_the_year() -> None:
    """A long episode, a relapse and an event of 2025 are not counted."""
    long = SicknessEpisode("long", date(2026, 3, 1), date(2026, 3, 20))
    relapse = _short(3, relapse_of="e2")
    old = SicknessEpisode("old", date(2025, 12, 1), date(2025, 12, 2))
    now = _short(9)
    assert short_rank(_SPEC, now, (*_earlier(3), long, relapse, old)) == (4, 6)


@pytest.mark.parametrize("fact", ["stated", "hospital", "serious"])
def test_an_exempt_event_is_neither_deducted_nor_counted(fact: str) -> None:
    """Art. 43 G c. 3, for the event of the run and for an earlier one."""
    facts: dict[str, dict[str, Any]] = {
        "stated": {"short_absence_exempt": True},
        "hospital": {"hospital_stays": ((_short(5).started_on, _short(5).ended_on),)},
        "serious": {"serious_illness": True},
    }
    exempt = replace(_short(5), **facts[fact])
    span = (exempt.started_on, exempt.ended_on)
    assert with_short_deduction(_pay(), exempt, span, _terms(_earlier(5))) == _pay()
    assert short_rank(_SPEC, _short(6), (*_earlier(5), exempt)) == (6, 10)
    assert doubled_days(_SPEC, (*_earlier(11), _short(11)), _START, _LAST) == 2
    same = replace(_short(11), **facts["stated"])
    assert doubled_days(_SPEC, (*_earlier(11), same), _START, _LAST) == 0


def _first_of_january() -> SicknessEpisode:
    first = date(2026, 1, 1)
    return replace(_short(30), started_on=first, ended_on=date(2026, 1, 2))


def _until_the_day_before() -> SicknessEpisode:
    eve = _short(11).started_on - timedelta(days=1)
    return replace(_short(30), started_on=eve - timedelta(days=1), ended_on=eve)


_SERIOUS = replace(_short(5), serious_illness=True)
_FREE = _SPEC.model_copy(
    update={
        "max_days": 6,
        "bands": (
            ShortDeductionBand(from_event=1, amount=Decimal(45)),
            ShortDeductionBand(from_event=5, amount=Decimal(40)),
        ),
        "early_from_event": None,
        "early_after_days": None,
        "double_from_event": None,
        "allowance": ShortSicknessAllowance(events=6, days=13),
    }
)


@pytest.mark.parametrize(
    ("earlier", "rank", "days", "amount"),
    [
        (_earlier(0), 0, 0, "0"),
        (_earlier(5), 0, 10, "0"),
        (_earlier(6), 1, 12, "45"),
        (_earlier(9), 4, 18, "45"),
        (_earlier(10), 5, 20, "40"),
        (tuple(reversed(_earlier(10))), 5, 20, "40"),
        ((_short(0, 13),), 0, 13, "0"),
        ((_short(0, 14),), 1, 14, "45"),
        ((_short(0, 14), _short(2, 7)), 1, 21, "45"),
        ((_short(0, 14), _short(2, 6)), 2, 20, "45"),
        ((_short(0, 14), _short(2, 2, relapse_of="e0")), 1, 16, "45"),
        ((*_earlier(5), _short(5, relapse_of="e4")), 0, 12, "0"),
        ((*_earlier(5), _short(5, relapse_of="e4"), _short(6)), 1, 14, "45"),
        ((*_earlier(5), _SERIOUS), 0, 10, "0"),
        (
            (replace(_short(5), serious_illness=True), *_earlier(5), _short(6)),
            1,
            12,
            "45",
        ),
        ((_old(date(2026, 1, 13)),), 0, 13, "0"),
        ((_old(date(2026, 1, 14)),), 1, 14, "45"),
        ((_old(date(2025, 12, 31)), *_earlier(5)), 0, 10, "0"),
        ((_old(date(2026, 1, 1)), *_earlier(5)), 0, 11, "0"),
        ((_old(date(2025, 12, 31)), *_earlier(6)), 1, 12, "45"),
        ((*_earlier(6), _short(12)), 1, 12, "45"),
        ((*_earlier(6), _short(11)), 1, 12, "45"),
        ((_short(0, 13), _short(2)), 1, 15, "45"),
        ((*_earlier(5), _first_of_january()), 1, 12, "45"),
        ((_until_the_day_before(),), 0, 2, "0"),
    ],
)
def test_the_rank_past_the_free_sickness(
    earlier: tuple[SicknessEpisode, ...], rank: int, days: int, amount: str
) -> None:
    """Appendix B p. 200: free to 6 events and 13 days, then four at 45."""
    assert short_rank(_FREE, _short(11), earlier) == (rank, days)
    assert _FREE.amount(rank, days) == Decimal(amount)


def _terms(
    history: tuple[SicknessEpisode, ...],
    spec: ShortSicknessDeductions | None = _SPEC,
) -> SicknessTerms:
    sick = _SICKNESS.model_copy(update={"short_absence_deductions": spec})
    rules = cast("SickPayRules", SimpleNamespace(ccnl=sick))
    return SicknessTerms(history=SicknessHistory(history), rules=rules)


def _pay(carenza: str = "20", integration: str = "100") -> EpisodePay:
    return EpisodePay(
        (), (), Decimal(200), Decimal(80), Decimal(integration), Decimal(carenza)
    )


def test_the_deduction_from_the_waiting_days_then_the_integration() -> None:
    """The 6th event: 35, 20 from the carenza and 15 from the integration."""
    episode = _short(5)
    span = (episode.started_on, episode.ended_on)
    pay = with_short_deduction(_pay(), episode, span, _terms(_earlier(5)))
    assert pay is not None
    assert (pay.carenza, pay.integration, pay.inps) == (_D(0), _D(85), _D(80))


def test_never_the_inps_indemnity() -> None:
    """The 9th event, 45, against 30 of employer pay: 30."""
    episode = _short(8)
    span = (episode.started_on, episode.ended_on)
    pay = with_short_deduction(_pay("10", "20"), episode, span, _terms(_earlier(8)))
    assert pay is not None
    assert (pay.carenza, pay.integration, pay.inps) == (_D(0), _D(0), _D(80))


@pytest.mark.parametrize("case", ["no_rule", "long", "later_run", "no_pay"])
def test_no_deduction(case: str) -> None:
    """No rule, a long episode, a run after its first day, or no pay."""
    episode = _short(5, days=6) if case == "long" else _short(5)
    first = episode.started_on + timedelta(days=1 if case == "later_run" else 0)
    terms = _terms(_earlier(5), None if case == "no_rule" else _SPEC)
    pay = None if case == "no_pay" else _pay()
    assert with_short_deduction(pay, episode, (first, episode.ended_on), terms) == pay


def test_the_days_count_twice_from_the_twelfth_event() -> None:
    """Twelve events of 2 days: the 12th counts its 2 days again."""
    episodes = _earlier(12)
    last = episodes[-1].ended_on
    assert doubled_days(_SPEC, episodes, _START, last) == 2
    thirteen = _earlier(13)
    assert (
        doubled_days(_SPEC, thirteen, thirteen[11].started_on, thirteen[12].ended_on)
        == 4
    )
    assert doubled_days(_SPEC, episodes, _START, last - timedelta(days=5)) == 0
    assert doubled_days(None, episodes, _START, last) == 0
    no_double = _SPEC.model_copy(update={"double_from_event": None})
    assert doubled_days(no_double, episodes, _START, last) == 0


def test_the_notice_of_a_short_event() -> None:
    """Only a short event under deductions left unstated."""
    notice = short_notice(_SPEC, _short(0, days=5))
    assert notice is not None
    assert (notice.code, notice.status, notice.capability, notice.blocks) == (
        "short_sickness_deductions_unstated",
        CalculationStatus.PROVISIONAL,
        "sickness",
        False,
    )
    assert notice.message == (
        "the CCNL deducts 35.00 or 45.00 EUR on the repeated short sickness events "
        "of a year, only in a company whose yearly absence rate reached 4.7%: not "
        "applied; state EmployerProfile.options['short_sickness_deductions']"
    )
    assert short_notice(_SPEC, _short(0, days=6)) is None
    assert short_notice(None, _short(0)) is None


def _ctx(
    options: dict[str, str], weekly: int | None = None, full: int | None = None
) -> RunContext:
    request = SimpleNamespace(
        employer=SimpleNamespace(options=options),
        weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=None if full is None else WeeklyHours(Decimal(full)),
    )
    contract = SimpleNamespace(ccnl=load_ccnl("igiene-ambientale-utilitalia"))
    return cast("RunContext", SimpleNamespace(request=request, contract=contract))


_APPLIED = {"short_sickness_deductions": "applied"}


@pytest.mark.parametrize(
    ("options", "weekly", "full", "first", "notice"),
    [
        ({}, None, None, None, True),
        ({"short_sickness_deductions": "not_applied"}, None, None, None, False),
        (_APPLIED, None, None, "35.00", False),
        (_APPLIED, 38, 38, "35.00", False),
        (_APPLIED, 19, None, "35.00", False),
        (_APPLIED, 19, 38, "17.500", False),
    ],
)
def test_the_option(
    options: dict[str, str],
    weekly: int | None,
    full: int | None,
    first: str | None,
    notice: bool,
) -> None:
    """Applied when stated (part time in proportion), else a notice."""
    rules, unstated = applied_rules(_SICKNESS, _ctx(options, weekly, full))
    assert rules is not None
    spec = rules.short_absence_deductions
    assert (None if spec is None else spec.bands[0].amount) == (
        None if first is None else Decimal(first)
    )
    assert (unstated is not None) is notice


def test_without_a_rule_the_option_is_not_read() -> None:
    """A CCNL without short deductions, or without sickness rules."""
    plain = _SICKNESS.model_copy(update={"short_absence_deductions": None})
    unread = cast("RunContext", SimpleNamespace())
    assert applied_rules(plain, unread) == (plain, None)
    assert applied_rules(None, unread) == (None, None)


def test_full_time_does_not_replace_the_deduction_rule() -> None:
    """38 hours out of 38 are not a part-time reduction."""
    assert _for_hours(_SPEC, _ctx(_APPLIED, 38, 38)) is _SPEC


def test_a_proportional_rule_needs_the_hours() -> None:
    """A rule not in proportion keeps its amounts for part time."""
    fixed = _SPEC.model_copy(update={"part_time_proportional": False})
    sick = _SICKNESS.model_copy(update={"short_absence_deductions": fixed})
    rules, _ = applied_rules(sick, _ctx(_APPLIED, 19, 38))
    assert rules is not None
    assert rules.short_absence_deductions == fixed


@pytest.mark.parametrize(
    "data",
    [
        {
            "bands": [
                {"from_event": 9, "amount": "45"},
                {"from_event": 6, "amount": "35"},
            ]
        },
        {"bands": [{"from_event": 6, "amount": "35"}], "early_from_event": 5},
    ],
    ids=["decreasing", "early_alone"],
)
def test_the_model_checks(data: dict[str, object]) -> None:
    """Bands increase in rank; the early rule has both parts."""
    with pytest.raises(ValidationError):
        ShortSicknessDeductions.model_validate({
            "max_days": 5,
            "provenance": {"status": "missing"},
            **data,
        })
