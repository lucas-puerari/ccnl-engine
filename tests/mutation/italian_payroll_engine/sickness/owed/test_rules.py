"""The sick pay without some elements, from a day on, and a missed check."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.owed.models import OwedSickPay
from italian_payroll_engine.sickness.owed.rules import (
    hourly_share,
    kept_share,
    owed_treatment,
    pay_share,
    share_without,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules

_D = Decimal
_FIRST = date(2026, 9, 1)
_CODES = ("LINE", "OUT", "KIND")


def _allowance(code: str, **flags: bool) -> Allowance:
    period = {"valid_from": "2020-01-01", "valid_until": None, "value": "0"}
    return Allowance.model_validate({
        "code": code,
        "description": code,
        "monthly": {"periods": [period]},
        **flags,
    })


def _chain(base: int = 1500) -> MonthlyPayChain:
    """Return 1,500 of minimo, 100 of seniority and 400 of line work.

    Returns:
        The chain, with one element no absence deducts and one in kind.
    """
    return MonthlyPayChain(
        base=_D(base),
        seniority=_D(100) if base else _D(0),
        allowances=(
            (_allowance("LINE"), _D(400) if base else _D(0)),
            (_allowance("OUT", absence_relevant=False), _D(70)),
            (_allowance("KIND", in_kind=True), _D(90)),
        ),
    )


def _rules(
    owed: OwedSickPay | None, share: str = "0.80", *, cover: bool = True
) -> SickPayRules:
    return cast(
        "SickPayRules",
        SimpleNamespace(
            pay_share=_D(share),
            ccnl=SimpleNamespace(owed=owed),
            inps=SimpleNamespace(band_rate=lambda _: _D("0.50")),
            inps_cover=cover,
        ),
    )


def _ill(
    *,
    missed: bool = False,
    checked: date | None = None,
    stay: tuple[date, date] | None = None,
) -> SicknessEpisode:
    return SicknessEpisode(
        "ill",
        _FIRST,
        _FIRST + timedelta(days=29),
        missed_check_on=date(2026, 9, 20) if missed else None,
        checked_until=checked,
        hospital_stays=None if stay is None else (stay,),
    )


def _whole(_index: int, _day: date) -> CcnlDay:
    return CcnlDay(beyond_comporto=False, rate=_D(1), carenza_rate=_D(1))


def _day(
    episode: SicknessEpisode, rules: SickPayRules, index: int
) -> tuple[Decimal, Decimal]:
    found = owed_treatment(_whole, episode, rules)(
        index, _FIRST + timedelta(days=index - 1)
    )
    return found.rate, found.carenza_rate


def test_the_share_without_some_elements() -> None:
    """1,600 of the 2,000 an absence deducts; the others are not of it."""
    assert share_without(_chain(), _CODES) == _D("0.80")
    assert share_without(_chain(), ("OTHER",)) == _D(1)
    assert share_without(_chain(0), _CODES) == _D(1)
    clause = OwedSickPay(excluded=("LINE",))
    assert pay_share(_chain(), clause) == _D("0.80")
    assert pay_share(None, clause) == _D(1)
    assert pay_share(_chain(), None) == _D(1)


@pytest.mark.parametrize(
    ("days", "index", "share"),
    [
        pytest.param(0, 1, "0.80", id="every-day"),
        pytest.param(10, 10, "1", id="tenth"),
        pytest.param(10, 11, "0.80", id="eleventh"),
    ],
)
def test_the_elements_are_left_out_after_the_days(
    days: int, index: int, share: str
) -> None:
    """80% of the pay after the days that count every element."""
    clause = OwedSickPay(excluded=("LINE",), excluded_after_days=days)

    assert _day(_ill(), _rules(clause), index) == (_D(share), _D(share))


def test_a_treatment_on_the_whole_pay_is_left_as_it_is() -> None:
    """Nothing left out and no missed check; a share alone needs no clause."""
    assert owed_treatment(_whole, _ill(), _rules(None, "1")) is _whole
    assert _day(_ill(), _rules(None), 1) == (_D("0.80"), _D("0.80"))


@pytest.mark.parametrize(
    ("index", "cover", "paid"),
    [
        pytest.param(10, True, ("0.50", "0"), id="first-days"),
        pytest.param(11, True, ("0.65", "0.40"), id="later"),
        pytest.param(11, False, ("0.40", "0.40"), id="without-inps"),
    ],
)
def test_a_missed_check_takes_the_part_of_the_employer(
    index: int, cover: bool, paid: tuple[str, str]
) -> None:
    """At 80% of the pay INPS gives 50% and the employer 30%.

    Nothing of the employer for ten days, then half: 0.50 + 0.15 = 0.65, a
    waiting day 0.40, and 0.40 on a day INPS does not cover.
    """
    clause = OwedSickPay(missed_check_days=10)
    rules = _rules(clause, "0.80", cover=cover)

    assert _day(_ill(missed=True), rules, index) == (_D(paid[0]), _D(paid[1]))


@pytest.mark.parametrize(
    ("episode", "index", "rate"),
    [
        pytest.param(_ill(missed=True, checked=date(2026, 9, 3)), 3, "1", id="seen"),
        pytest.param(_ill(missed=True, checked=date(2026, 9, 3)), 4, "0.50", id="then"),
        pytest.param(
            _ill(missed=True, stay=(date(2026, 9, 4), date(2026, 9, 5))),
            3,
            "0.50",
            id="before-the-stay",
        ),
        pytest.param(
            _ill(missed=True, stay=(date(2026, 9, 4), date(2026, 9, 5))),
            4,
            "1",
            id="first-of-the-stay",
        ),
        pytest.param(
            _ill(missed=True, stay=(date(2026, 9, 4), date(2026, 9, 5))),
            5,
            "1",
            id="last-of-the-stay",
        ),
    ],
)
def test_the_days_a_missed_check_leaves_whole(
    episode: SicknessEpisode, index: int, rate: str
) -> None:
    """Those of a stay in hospital or that an earlier check confirmed."""
    rules = _rules(OwedSickPay(missed_check_days=10), "1")

    assert _day(episode, rules, index)[0] == _D(rate)


@pytest.mark.parametrize("clause", [None, OwedSickPay()], ids=["no-rule", "silent"])
def test_a_missed_check_needs_a_clause(clause: OwedSickPay | None) -> None:
    """A CCNL without one does not say what is lost."""
    with pytest.raises(MissingRuleError, match="the CCNL states no loss") as raised:
        _day(_ill(missed=True), _rules(clause), 1)

    assert str(raised.value) == (
        "no sickness value on 2026-09-01: the CCNL states no loss of the sick pay "
        "for a missed medical check"
    )
    assert raised.value.as_of == _FIRST
    assert raised.value.feature == "sickness"


def test_without_a_missed_check_the_whole_share_is_kept() -> None:
    """The clause is not read."""
    episode = SicknessEpisode("e", date(2026, 3, 2), date(2026, 3, 10))

    assert kept_share(episode, None, 1, date(2026, 3, 2)) == 1


@pytest.mark.parametrize(
    ("probation", "day", "after", "share"),
    [
        pytest.param(10, 10, True, "0", id="last-day-of-it"),
        pytest.param(10, 11, True, "1", id="day-after"),
        pytest.param(None, 1, True, "1", id="end-not-stated"),
        pytest.param(10, 1, False, "1", id="paid-from-the-start"),
    ],
)
def test_the_pay_by_the_hour_starts_after_the_probation(
    probation: int | None, day: int, after: bool, share: str
) -> None:
    """The coefficients and the percentages of a day, for who is out of it."""
    until = None if probation is None else date(2026, 9, probation)
    rules = cast(
        "SickPayRules",
        SimpleNamespace(
            ccnl=SimpleNamespace(owed=None, after_probation=after),
            worker=SimpleNamespace(probation_until=until),
        ),
    )
    assert hourly_share(_ill(), rules, day, date(2026, 9, day)) == _D(share)


def test_the_pay_by_the_hour_of_a_missed_check() -> None:
    """The clause of the CCNL lowers it; without rules there is no clause."""
    rules = cast(
        "SickPayRules",
        SimpleNamespace(
            ccnl=SimpleNamespace(
                owed=OwedSickPay(missed_check_days=10, missed_check_share=_D("0.25")),
                after_probation=True,
            ),
            worker=SimpleNamespace(probation_until=None),
        ),
    )
    ill = _ill(missed=True)
    assert hourly_share(ill, rules, 10, _FIRST) == _D(0)
    assert hourly_share(ill, rules, 11, _FIRST) == _D("0.75")
    assert hourly_share(_ill(), None, 1, _FIRST) == _D(1)
    with pytest.raises(MissingRuleError):
        hourly_share(ill, None, 1, _FIRST)
