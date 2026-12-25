"""The CCNL rate of a sick segment and the agreed share of the pay."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.sickness.cumulation.rules import CcnlDay
from ccnl_engine.sickness.day.rules import SickDayKind, SickDaySegment
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.sickness.pay.agreed.rules import ccnl_rate, treatment_pay
from ccnl_engine.sickness.term.rules import SicknessTerms

if TYPE_CHECKING:
    from ccnl_engine.sickness.day.models import SickPayRules
    from ccnl_engine.sickness.models import SicknessHistory

_EPISODE = SicknessEpisode("e", date(2026, 3, 2), date(2026, 3, 10))
_FIRST = date(2026, 3, 5)
_HALF = Decimal("0.5")


def _rules(
    probation_until: date | None = None, *, episode: SicknessEpisode = _EPISODE
) -> SickPayRules:
    """Return rules whose treatment pays 0.5 on day 4, 5 March, alone.

    Returns:
        The rules of a CCNL that pays after the probation.
    """

    def treatment(asked_of: SicknessEpisode, _history: SicknessHistory) -> object:
        def day(index: int, on: date) -> CcnlDay:
            asked = (asked_of, index, on) == (episode, 4, _FIRST)
            return CcnlDay(False, _HALF if asked else Decimal(0), Decimal(1))

        return day

    return cast(
        "SickPayRules",
        SimpleNamespace(
            treatment=treatment,
            worker=SimpleNamespace(probation_until=probation_until),
            ccnl=SimpleNamespace(
                after_probation=True, hospital_employer_share=None, entitlement=None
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
