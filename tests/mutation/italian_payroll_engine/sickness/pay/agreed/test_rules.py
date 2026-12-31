"""The CCNL rate of a sick segment and the agreed share of the pay."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.agreed.rules import (
    ccnl_rate,
    normal_waiting_pay,
    treatment_pay,
    waiting_global_issues,
)
from italian_payroll_engine.sickness.term.rules import SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.models import SicknessHistory
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay

_EPISODE = SicknessEpisode("e", date(2026, 3, 2), date(2026, 3, 10))
_FIRST = date(2026, 3, 5)
_HALF = Decimal("0.5")


def _rules(
    probation_until: date | None = None,
    *,
    episode: SicknessEpisode = _EPISODE,
    lost_days: int = 3,
) -> SickPayRules:
    """Return rules whose treatment pays 0.5 on day 4, 5 March, alone.

    Returns:
        The rules of a CCNL that pays after the probation.
    """

    def treatment(asked_of: SicknessEpisode, history: SicknessHistory) -> object:
        assert history == SicknessTerms().history

        def day(index: int, on: date) -> CcnlDay:
            asked = (asked_of, index, on) == (episode, 4, _FIRST)
            return CcnlDay(False, _HALF if asked else Decimal(0), Decimal(1))

        return day

    return cast(
        "SickPayRules",
        SimpleNamespace(
            treatment=treatment,
            worker=SimpleNamespace(probation_until=probation_until),
            pay_share=Decimal(1),
            inps_cover=True,
            inps=SimpleNamespace(band_rate=lambda _index: Decimal("0.2")),
            ccnl=SimpleNamespace(
                after_probation=True,
                hospital_employer_share=None,
                entitlement=None,
                normal_waiting_until_days=None,
                owed=SimpleNamespace(
                    missed_check_days=lost_days,
                    missed_check_until_end=False,
                    missed_check_share=Decimal("0.4"),
                    excluded_after_days=0,
                ),
            ),
        ),
    )


def _segment(
    kind: SickDayKind = SickDayKind.INDEMNIFIED,
    worker: str = "0.6666",
    inps: str = "0.6666",
) -> SickDaySegment:
    return SickDaySegment(
        _FIRST, date(2026, 3, 10), 4, kind, Decimal(inps), Decimal(worker)
    )


@pytest.mark.parametrize(
    ("segment", "probation", "rate"),
    [
        (_segment(), None, "0.5"),
        (_segment(), date(2026, 3, 5), "0"),
        (_segment(), date(2026, 3, 4), "0.5"),
        (_segment(worker="1"), None, "1"),
        (_segment(SickDayKind.CARENZA, "0", "0"), None, "0"),
    ],
    ids=["half", "probation", "after-probation", "above-inps", "waiting"],
)
def test_the_rate_is_the_one_of_the_ccnl(
    segment: SickDaySegment, probation: date | None, rate: str
) -> None:
    """A half pay floored at the INPS 66.66% is still a half pay."""
    found = ccnl_rate(segment, _EPISODE, _rules(probation), SicknessTerms())

    assert found == Decimal(rate)


def test_the_treatment_is_of_the_whole_pay() -> None:
    """Half of 300.00 and of 1,300 x 6 / 26 = 300.00: 300.00; none agreed, 0."""
    share = Decimal(6) / Decimal(26)
    terms = SicknessTerms(agreed_share=Decimal(1300))

    def pay(of: SicknessTerms) -> Decimal:
        return treatment_pay(
            _segment(), _EPISODE, _rules(), of, Decimal(300), share
        ).quantize(Decimal("0.0001"))

    assert pay(terms) == Decimal(300)
    assert pay(SicknessTerms()) == Decimal(0)


def test_an_illness_inps_denies_pays_the_share_at_the_whole_rate() -> None:
    """The base keeps the employer's 0.25, the diaria takes the CCNL 0.5.

    300.00 x 0.25 = 75.00 and 1,300 x 6 / 26 x 0.5 = 150.00: 225.00.
    """
    denied = replace(_EPISODE, inps_recognized=False)
    segment = _segment(worker="0.25", inps="0")
    terms = SicknessTerms(agreed_share=Decimal(1300))
    share = Decimal(6) / Decimal(26)

    rules = _rules(episode=denied)
    paid = treatment_pay(segment, denied, rules, terms, Decimal(300), share)

    assert ccnl_rate(segment, denied, rules, terms) == _HALF
    assert paid.quantize(Decimal("0.0001")) == Decimal(225)


def test_the_piecework_is_of_the_days_of_the_segment() -> None:
    """Half of 300.00 and of the 12.00 and 8.00 from the 5th to the 10th: 160.00."""
    profit = {
        date(2026, 3, 4): Decimal(99),
        _FIRST: Decimal(12),
        date(2026, 3, 10): Decimal(8),
        date(2026, 3, 11): Decimal(99),
    }
    terms = SicknessTerms(piecework=profit)
    paid = treatment_pay(
        _segment(), _EPISODE, _rules(), terms, Decimal(300), Decimal(1)
    )

    assert paid == Decimal(160)


@pytest.mark.parametrize(
    ("kind", "lost_days", "probation", "paid"),
    [
        (SickDayKind.INDEMNIFIED, 3, None, "120.00"),
        (SickDayKind.INDEMNIFIED, 4, None, "60.00"),
        (SickDayKind.INDEMNIFIED, 3, date(2026, 3, 5), "0"),
        (SickDayKind.CARENZA, 3, None, "80.0"),
    ],
    ids=["later-days", "first-days", "probation", "waiting"],
)
def test_a_missed_check_takes_the_employer_part(
    kind: SickDayKind, lost_days: int, probation: date | None, paid: str
) -> None:
    """INPS pays 0.2 of the 0.5 on the fixed pay and nothing on the average.

    0.6 of the employer's part is kept: 300 x (0.2 + 0.3 x 0.6) = 114.00 and
    20 x 0.5 x 0.6 = 6.00; on the days the clause pays nothing for 300 x 0.2 = 60.00.
    A waiting day has the rate of the segment, 0.25, with the loss in it: 80.00.
    """
    missed = replace(_EPISODE, missed_check_on=date(2026, 3, 3))
    segment = _segment(kind, "0.25" if kind is SickDayKind.CARENZA else "0.2", "0.2")
    terms = SicknessTerms(piecework={_FIRST: Decimal(20)})
    rules = _rules(probation, episode=missed, lost_days=lost_days)

    assert treatment_pay(
        segment, missed, rules, terms, Decimal(300), Decimal(1)
    ) == Decimal(paid)


def test_a_missed_check_after_a_valid_one_leaves_the_earlier_days() -> None:
    """Checked until the 5th: 300 x 0.5 = 150.00 and 20 x 0.5 = 10.00."""
    missed = replace(
        _EPISODE, missed_check_on=date(2026, 3, 9), checked_until=date(2026, 3, 5)
    )
    terms = SicknessTerms(piecework={_FIRST: Decimal(20)})
    segment = _segment(worker="0.2", inps="0.2")

    assert treatment_pay(
        segment, missed, _rules(episode=missed), terms, Decimal(300), Decimal(1)
    ) == Decimal(160)


_WAITING = _segment(SickDayKind.CARENZA, "1", "0")


def _waiting_rules(cutoff: int | None = 5) -> SickPayRules:
    return cast(
        "SickPayRules",
        SimpleNamespace(ccnl=SimpleNamespace(normal_waiting_until_days=cutoff)),
    )


def _terms(
    episode: SicknessEpisode,
    offset: int = 0,
    rules: SickPayRules | None = None,
    share: str = "0",
) -> SicknessTerms:
    """Return the terms of an episode that goes on from ``offset`` earlier days.

    Returns:
        The terms, whose history knows that episode alone.
    """
    history = SimpleNamespace(offset=lambda of: offset if of is episode else 99)
    return cast(
        "SicknessTerms",
        SimpleNamespace(
            history=history, rules=rules, agreed_share=Decimal(share), piecework={}
        ),
    )


@pytest.mark.parametrize(
    ("ended", "certified", "offset", "cutoff", "normal"),
    [
        (6, None, 0, 5, True),
        (7, None, 0, 5, False),
        (3, 7, 0, 5, False),
        (5, None, 1, 5, True),
        (5, None, 2, 5, False),
        (3, None, 0, None, False),
    ],
    ids=["five", "six", "certified", "relapse-five", "relapse-six", "no-clause"],
)
def test_a_short_illness_has_the_normal_pay_on_waiting_days(
    ended: int, certified: int | None, offset: int, cutoff: int | None, *, normal: bool
) -> None:
    """From 2 March: five days end on the 6th, the relapse adds the earlier ones."""
    episode = SicknessEpisode(
        "e",
        date(2026, 3, 2),
        date(2026, 3, ended),
        certified_until=date(2026, 3, certified) if certified else None,
    )
    rules, terms = _waiting_rules(cutoff), _terms(episode, offset)

    assert normal_waiting_pay(_WAITING, episode, rules, terms) is normal
    assert not normal_waiting_pay(_segment(), episode, rules, terms)


@pytest.mark.parametrize(
    ("ended", "addition", "paid"),
    [(6, "260", "0"), (10, "260", "15"), (10, None, "5"), (10, "0", "5")],
    ids=["short", "stated", "unstated", "none"],
)
def test_a_longer_illness_adds_the_global_pay_of_the_waiting_days(
    ended: int, addition: str | None, paid: str
) -> None:
    """(130.00 agreed + 260.00 stated) / 26 = 15.00; a short illness has none."""
    episode = SicknessEpisode(
        "e",
        date(2026, 3, 2),
        date(2026, 3, ended),
        waiting_monthly_global_addition=Decimal(addition) if addition else None,
    )
    found = treatment_pay(
        _WAITING,
        episode,
        _waiting_rules(),
        _terms(episode, share="130"),
        Decimal(0),
        Decimal(1) / Decimal(26),
    )

    assert found.quantize(Decimal("0.0001")) == Decimal(paid)


def test_the_global_addition_is_for_the_waiting_days_of_that_clause() -> None:
    """Half of 130.00 on an indemnified day; 130.00 on one without the clause."""
    episode = replace(_EPISODE, waiting_monthly_global_addition=Decimal(260))
    terms = SicknessTerms(agreed_share=Decimal(130))
    rules = _rules(episode=episode)

    def pay(segment: SickDaySegment) -> Decimal:
        return treatment_pay(segment, episode, rules, terms, Decimal(0), Decimal(1))

    assert pay(_WAITING) == Decimal(130)
    rules.ccnl.normal_waiting_until_days = 5  # type: ignore[misc]
    assert pay(_segment()) == Decimal(65)


def test_an_unstated_global_pay_of_the_waiting_days_is_noticed() -> None:
    """The notice asks for the addition, and only when a waiting day needs it."""
    pay = cast(
        "EpisodePay", SimpleNamespace(carenza=1, segments=(_segment(), _WAITING))
    )
    unpaid = cast("EpisodePay", SimpleNamespace(carenza=0, segments=(_segment(),)))
    short = replace(_EPISODE, ended_on=date(2026, 3, 6))
    stated = replace(_EPISODE, waiting_monthly_global_addition=Decimal(0))
    rules = _waiting_rules()

    (issue,) = waiting_global_issues(_EPISODE, _terms(_EPISODE, rules=rules), pay)

    assert issue.code == "sickness_global_waiting_wage_unknown"
    assert issue.fact == "waiting_monthly_global_addition"
    assert issue.capability == "sickness"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.FACT
    for episode, of, found in (
        (short, rules, pay),
        (stated, rules, pay),
        (_EPISODE, rules, unpaid),
        (_EPISODE, rules, None),
        (_EPISODE, _waiting_rules(None), pay),
        (_EPISODE, None, pay),
    ):
        assert waiting_global_issues(episode, _terms(episode, rules=of), found) == ()
