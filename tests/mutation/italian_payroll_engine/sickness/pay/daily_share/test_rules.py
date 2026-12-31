"""Direct checks of the daily reference-wage share added to sickness pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.daily_share import rules
from italian_payroll_engine.sickness.term.rules import SicknessTerms

_D = Decimal
_FIRST, _LAST = date(2026, 12, 30), date(2027, 1, 1)


@pytest.mark.parametrize(
    ("kind", "excluded", "wage", "integration", "waiting"),
    [
        (SickDayKind.CARENZA, False, "100.05", "20", "37.02"),
        (SickDayKind.INDEMNIFIED, False, "100.05", "50.02", "7"),
        (SickDayKind.CARENZA, True, "100.05", "20", "7"),
        (SickDayKind.INDEMNIFIED, False, None, "20", "7"),
    ],
)
def test_share_is_added_to_the_correct_post_valuation_line(
    kind: SickDayKind,
    *,
    excluded: bool,
    wage: str | None,
    integration: str,
    waiting: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Three days at 10% of 100.05 add 30.02 once, on just one pay line."""
    valued = Mock(return_value=(_D(40), _D(20), _D(7)))
    monkeypatch.setattr(rules, "with_reference_wage", valued)
    terms = SicknessTerms()
    episode = SicknessEpisode(
        "span",
        _FIRST,
        _LAST,
        contractual_daily_wage_by_year=None
        if wage is None
        else {2026: _D(wage), 2027: _D(200)},
    )
    segment = SickDaySegment(
        _FIRST, _LAST, 1, kind, _D(".5"), _D(".8"), daily_share=_D(".1")
    )
    paid = (_D(35), _D(15), _D(3))
    assert rules.with_daily_share(paid, segment, episode, terms, excluded=excluded) == (
        _D(40),
        _D(integration),
        _D(waiting),
    )
    valued.assert_called_once_with(paid, segment, episode, terms, excluded=excluded)
