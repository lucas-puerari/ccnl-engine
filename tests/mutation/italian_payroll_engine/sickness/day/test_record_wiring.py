"""Direct checks of sick-day treatment and the dates sent to its helpers."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day import rules as day_rules
from italian_payroll_engine.sickness.day.annual.rules import InpsDays, JobState
from italian_payroll_engine.sickness.day.fixed_term.rules import FixedTermLimit
from italian_payroll_engine.sickness.day.recognition.rules import denied_day
from italian_payroll_engine.sickness.day.rules import (
    SickDayKind,
    _classify,
    _Day,
    _job_state,
    _walk,
    classify_days,
)
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from tests.mutation.italian_payroll_engine.sickness.day.test_rules import _rules

_DAY = date(2026, 1, 1)
_ZERO = Decimal(0)
_ONE = Decimal(1)


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        ("ordinary", _Day(SickDayKind.INDEMNIFIED, Decimal("0.50"), Decimal("0.60"))),
        (
            "beyond",
            _Day(SickDayKind.BEYOND_COMPORTO, Decimal("0.50"), Decimal("0.50"), True),
        ),
        (
            "unpaid",
            _Day(SickDayKind.INDEMNIFIED, Decimal("0.50"), Decimal("0.50"), True),
        ),
        ("fixed", _Day(SickDayKind.FIXED_TERM_LIMIT, _ZERO, _ZERO)),
        (
            "probation",
            _Day(
                SickDayKind.INDEMNIFIED,
                Decimal("0.50"),
                Decimal("0.50"),
                ccnl_rate=_ZERO,
            ),
        ),
        (
            "lost",
            _Day(
                SickDayKind.INDEMNIFIED,
                Decimal("0.20"),
                Decimal("0.20"),
                lost=Decimal("0.30"),
                ccnl_rate=Decimal("0.40"),
            ),
        ),
    ],
)
def test_classify_preserves_the_insurer_and_employer_parts(
    mode: str, expected: _Day
) -> None:
    """On a €100 basis: ordinary €50 + €10, direct €50, or €20 after €30 lost."""
    rules = _rules()
    ccnl = rules.ccnl.model_copy(
        update={
            "hospital_employer_share": Decimal("0.40"),
            "after_probation": mode == "probation",
            "integration_follows_indemnity": mode == "lost",
        }
    )
    rules = replace(rules, ccnl=ccnl, worker=SicknessWorker(probation_until=_DAY))
    treatment = CcnlDay(
        mode == "beyond",
        Decimal("0.40" if mode == "lost" else "0.60"),
        _ONE,
        employer_unpaid=mode == "unpaid",
    )
    limit = (
        FixedTermLimit(3, None, 30, _DAY)
        if mode == "fixed"
        else FixedTermLimit(30, 3, 30, _DAY)
        if mode in {"beyond", "unpaid"}
        else None
    )
    share = Decimal("0.40") if mode == "lost" else _ONE

    assert (
        _classify(4, _DAY, rules, InpsDays(), (treatment, limit), share=share)
        == expected
    )


@pytest.mark.parametrize(("stated", "cover"), [(50, True), (49, False)])
def test_year_restart_walk_keeps_the_dated_and_recognition_inputs(
    stated: int, cover: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exactly 50 contributions still qualify; denied days have their own count."""
    start = date(2025, 12, 29)
    episode = SicknessEpisode(
        "restart",
        start,
        _DAY,
        daily_contributions=stated,
        inps_recognized=False,
        hospital_stays=((_DAY, _DAY),),
    )
    rules = _rules()
    rules = replace(
        rules, inps=rules.inps.model_copy(update={"min_daily_contributions": 50})
    )
    count = InpsDays()
    history = SicknessHistory()
    classify = Mock(wraps=_classify)
    denied = Mock(wraps=denied_day)
    extra = Mock(return_value=Decimal("0.15"))
    monkeypatch.setattr(day_rules, "_classify", classify)
    monkeypatch.setattr(day_rules, "denied_day", denied)
    monkeypatch.setattr(day_rules, "daily_share", extra)

    ((day, index, result),) = tuple(_walk(episode, (_DAY, _DAY), history, rules, count))

    assert (day, index, result.inps_rate) == (_DAY, 4, _ZERO)
    restart = classify.call_args_list[0]
    seen = restart.args[2]
    assert seen.inps_cover is cover
    assert restart.args[:2] == (4, _DAY)
    assert restart.args[3].used is count.denied[episode.episode_id]
    assert restart.args[5] == Decimal("0.15")
    assert restart.kwargs == {"hospital": True, "within": False}
    assert denied.call_args.args[1:] == (4, _DAY, seen)
    assert extra.call_args.kwargs["beyond_comporto"] is False


def test_classify_checks_the_start_and_splits_an_accessory_exemption(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Equal waiting pay is split when only the last day retains accessories."""
    first, last = date(2026, 3, 2), date(2026, 3, 3)
    episode = SicknessEpisode("accessory", first, last, excluded_comporto_days=(last,))
    ordinary = _rules()
    rules = replace(
        ordinary,
        ccnl=ordinary.ccnl.model_copy(update={"first_days_without_accessory_pay": 3}),
    )
    check = Mock()
    monkeypatch.setattr(SicknessHistory, "check", check)

    found = classify_days(episode, (first, last), SicknessHistory(), rules)

    check.assert_called_once_with(episode, first)
    assert tuple((s.first, s.last, s.worker_rate) for s in found) == (
        (first, first, _ONE),
        (last, last, _ONE),
    )


def test_only_the_employer_daily_share_can_keep_the_job_paid() -> None:
    """Even if no ordinary sickness rate applies, a €15 share is still pay."""
    day = _Day(SickDayKind.INDEMNIFIED, _ZERO, _ZERO, daily_share=Decimal("0.15"))
    assert _job_state(day, _rules(), 4, 4) is JobState.PAID
