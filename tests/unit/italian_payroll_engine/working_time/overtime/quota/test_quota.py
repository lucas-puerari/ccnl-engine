"""Federmeccanica art. 7: 8% more past the yearly 'quote esenti'.

"Per le ore di straordinario in regime di «quote esenti» dall'accordo
preventivo eccedenti le 40 ore annue, per i lavoratori turnisti e per i
lavoratori non turnisti che lavorino in aziende con oltre 200 dipendenti,
ovvero le 48 ore annue, per i lavoratori non turnisti che lavorino in
aziende fino a 200 dipendenti, sarà corrisposta una maggiorazione
aggiuntiva pari all'8%" (ipotesi of 22 November 2025, p. 35).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.working_time.overtime.quota.rules import (
    OvertimeExemptQuota,
    quota_hours,
    quota_premium,
)

_SLUG = "metalmeccanico-federmeccanica"
_DAY = date(2026, 3, 10)


def _rule() -> OvertimeExemptQuota:
    rules = load_ccnl(_SLUG).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    rule = rules.time_supplements.overtime_exempt_quota
    assert rule is not None
    return rule


@pytest.mark.parametrize(
    ("headcount", "shift", "quota"),
    [
        (300, None, 40),
        (300, False, 40),
        (50, True, 40),
        (None, True, 40),
        (50, False, 48),
        (200, False, 48),
        (201, False, 40),
        (50, None, None),
        (None, False, None),
    ],
)
def test_the_quota_follows_shift_and_headcount(
    headcount: int | None, shift: bool | None, quota: int | None
) -> None:
    """40 for shift workers and large firms, 48 for the others, else open."""
    assert quota_hours(_rule(), headcount, shift) == quota


def test_only_the_hours_past_the_quota_take_the_premium() -> None:
    """44 earlier hours and 10 more against 48: 6 hours at 8%."""
    event = OvertimeEvent(
        _DAY,
        hours=Decimal(10),
        exempt_quota_hours_before=Decimal(44),
        in_periodic_shift=False,
    )
    premium = quota_premium(event, _rule(), 50)
    assert premium is not None
    assert premium.hours == Decimal(6)
    assert premium.multiplier == Decimal("0.08") * 6 / 10
    assert not premium.unknown


def test_hours_already_past_the_quota_all_take_it() -> None:
    """60 earlier hours against 40: the whole event is past the quota."""
    event = OvertimeEvent(_DAY, hours=Decimal(5), exempt_quota_hours_before=Decimal(60))
    premium = quota_premium(event, _rule(), 300)
    assert premium is not None
    assert premium.hours == Decimal(5)


def test_hours_within_the_quota_take_nothing() -> None:
    """10 earlier hours and 8 more stay within 40."""
    event = OvertimeEvent(_DAY, hours=Decimal(8), exempt_quota_hours_before=Decimal(10))
    premium = quota_premium(event, _rule(), 300)
    assert premium is not None
    assert premium.multiplier == 0


def test_without_the_facts_the_premium_is_unknown() -> None:
    """No earlier hours: outside the regime; no shift status in a small firm."""
    rule = _rule()
    plain = OvertimeEvent(_DAY, hours=Decimal(8))
    small = OvertimeEvent(_DAY, hours=Decimal(8), exempt_quota_hours_before=Decimal(50))
    assert quota_premium(plain, rule, 300) is None
    second = quota_premium(small, rule, 50)
    assert second is not None
    assert second.unknown


def test_before_the_decorrenza_or_without_a_rule_there_is_none() -> None:
    """The ipotesi runs from 22 November 2025; other CCNLs set no premium."""
    before = OvertimeEvent(
        date(2025, 11, 21), hours=Decimal(8), exempt_quota_hours_before=Decimal(50)
    )
    assert quota_premium(before, _rule(), 300) is None
    assert quota_premium(before, None, 300) is None


def test_an_unknown_quota_still_shows_the_premium_rate() -> None:
    """Shifts unstated in a firm of 50: the 8% is known, the quota is not."""
    event = OvertimeEvent(_DAY, hours=Decimal(5), exempt_quota_hours_before=Decimal(60))

    premium = quota_premium(event, _rule(), 50)

    assert premium is not None
    assert (premium.unknown, premium.rate) == (True, Decimal("0.08"))
