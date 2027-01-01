"""What an episode hands to each part of its pay, one segment at a time.

Wednesday 11 to Monday 30 November 2026: 3 waiting days, then 11 working days
the INPS indemnifies.  The parts are replaced, so only the wiring is read.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay

_D = Decimal
_MODULE = "italian_payroll_engine.sickness.pay.handlers."
_NOTHING = (_D(0), _D(0), _D(0))
_CHAIN = MonthlyPayChain(_D(2200), _D(0), ())
_EPISODE = SicknessEpisode("e", date(2026, 11, 11), date(2026, 11, 30))
_WHOLE = (date(2026, 11, 11), date(2026, 11, 30))
_WEEKEND = (date(2026, 11, 14), date(2026, 11, 15))

_Calls = dict[str, list[tuple[tuple[Any, ...], dict[str, Any]]]]


def _terms(*, excluded: bool = False) -> SicknessTerms:
    inps = InpsSickPayRates(
        carenza_days=3,
        bands=[SickPayBand(day_from=4, day_to=180, rate=_D("0.5"))],
        annual_max_days=180,
        coverage=(SickPayCoverage(covered=True, source="synthetic test"),),
    )
    ccnl = SicknessRules(
        carenza_integration_rate=_D(1), full_pay_integration_rate=_D(1)
    ).model_copy(
        update={
            "apprentices_excluded": excluded,
            "hourly_employer_integration": "hourly clause",
            "counted_indemnity": "counted clause",
        }
    )
    return SicknessTerms(
        rules=SickPayRules(inps, True, ccnl),
        quota=DailyQuota(DailyDivisorMethod.BY_22, _D(22)),
        chain=_CHAIN,
        apprentice=excluded,
    )


def _pay(
    monkeypatch: pytest.MonkeyPatch,
    terms: SicknessTerms,
    span: tuple[date, date] = _WHOLE,
    *,
    ordinary: str = "0",
) -> tuple[EpisodePay, _Calls]:
    calls: _Calls = defaultdict(list)

    def replaced(name: str, result: object = None) -> None:
        def part(*args: Any, **kwargs: Any) -> Any:  # noqa: ANN401
            calls[name].append((args, kwargs))
            return args[0] if result is None else result

        monkeypatch.setattr(_MODULE + name, part)

    for name, result in (
        ("episode_daily_base", _D(60)),
        ("episode_share", _D(7)),
        ("insurer_ratei", _D(0)),
        ("ratei_of", _D(0)),
        ("rounding_of", _D(0)),
        ("treatment_pay", _D(0)),
        ("ordinary_segment_pay", _D(ordinary)),
        ("_segment_pay", _NOTHING),
        ("hourly_segment_pay", None),
        ("with_daily_share", None),
        ("_without_accessory", None),
        ("site_allowance_pay", None),
    ):
        replaced(name, result)
    pay = episode_pay(_EPISODE, span, terms)
    assert pay is not None
    return pay, calls


@pytest.mark.parametrize("excluded", [False, True])
def test_every_part_receives_its_own_segment(
    monkeypatch: pytest.MonkeyPatch, *, excluded: bool
) -> None:
    """The chain, the divisor and the exclusion reach each of the two segments."""
    terms = _terms(excluded=excluded)
    pay, calls = _pay(monkeypatch, terms)
    waiting, indemnified = pay.segments
    assert calls["episode_share"] == [
        ((_EPISODE, terms, _CHAIN, _D(60), "counted clause"), {})
    ]
    for segment, unit, position in (
        (waiting, pay.units[0], 0),
        (indemnified, pay.units[1], 1),
    ):
        assert calls["ordinary_segment_pay"][position][1] == {"unpaid": excluded}
        assert calls["_segment_pay"][position][1]["counted"] == _D(7)
        assert calls["rounding_of"][position][0] == (
            None,
            "e",
            segment,
            _D(60),
            terms,
            unit,
        )
        assert calls["hourly_segment_pay"][position] == (
            (_NOTHING, None, segment, _EPISODE, terms, _CHAIN, _D(22)),
            {"excluded": excluded},
        )
        assert calls["with_daily_share"][position] == (
            (_NOTHING, segment, _EPISODE, terms),
            {"excluded": excluded},
        )
        assert calls["site_allowance_pay"][position][0] == (
            _NOTHING,
            segment,
            _CHAIN,
            terms.rules.ccnl if terms.rules else None,
            _D(22),
        )


def test_the_unpaid_days_of_the_segments_add_up(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Nobody pays the 3 waiting days nor the 11 after them: 14."""
    pay, calls = _pay(monkeypatch, _terms())
    assert (pay.units, pay.unpaid) == ((_D(3), _D(11)), _D(14))
    # Days are left even when their ordinary pay is nil: not excluded.
    assert [kwargs["excluded"] for _, kwargs in calls["_segment_pay"]] == [False, False]


@pytest.mark.parametrize(("ordinary", "excluded"), [("0", True), ("5", False)])
def test_a_weekend_is_priced_only_for_a_pay_of_its_own(
    monkeypatch: pytest.MonkeyPatch, *, ordinary: str, excluded: bool
) -> None:
    """Saturday and Sunday are no unit of 22: no treatment is looked up."""
    pay, calls = _pay(monkeypatch, _terms(), _WEEKEND, ordinary=ordinary)
    assert pay.units == (_D(0),)
    assert calls["treatment_pay"] == []
    assert calls["_segment_pay"][0][1]["excluded"] is excluded
