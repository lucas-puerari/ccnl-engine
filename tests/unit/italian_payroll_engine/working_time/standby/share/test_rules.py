"""Hand oracle: standby paid as a share of the hour, Informatica PMI (Unimatica).

Art. 98: "un compenso specifico pari al 7% se feriale e al 10 % se festivo", "per
ogni ora di reperibilità".  Level 5, July 2026, no scatti: 2,065.18 / 169 = 12.22
an hour, 0.8554 and 1.2220 of standby; 16 hours 13.69, 24 of a holiday 29.33.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import StandbyEvent, StandbyKind
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.standby.share.models import StandbyHourShares
from italian_payroll_engine.working_time.standby.share.rules import (
    call_rate,
    share_pay,
)

_DAY = date(2026, 7, 7)

pytestmark = pytest.mark.census("informatica-pmi-unimatica")


def _shares(start: date) -> StandbyHourShares:
    period = ValidityPeriod(valid_from=start, valid_until=None, value=Decimal("0.07"))
    series = TimeSeries(periods=(period,))
    return StandbyHourShares(workday=series, holiday=series)


@pytest.mark.parametrize(
    ("start", "ruleset", "kind"),
    [
        pytest.param(
            date(2027, 1, 1), "sample", StandbyKind.HOURS, id="share-not-yet-in-force"
        ),
        pytest.param(date(2026, 1, 1), "ccnl", StandbyKind.HOURS, id="no-hourly-base"),
        pytest.param(
            date(2026, 1, 1), "sample", StandbyKind.WORKED_DAY, id="not-hours"
        ),
    ],
)
def test_what_cannot_be_read_is_a_missing_standby_rule(
    start: date, ruleset: str, kind: StandbyKind
) -> None:
    """The error names the feature, and the CCNL when the share is missing."""
    hourly = HourlyTerms(ruleset=ruleset)
    event = StandbyEvent(_DAY, kind, Decimal(8))

    with pytest.raises(MissingRuleError) as raised:
        share_pay(event, _shares(start), hourly)

    assert (raised.value.feature, raised.value.as_of) == ("standby", _DAY)
    if ruleset == "sample":
        assert raised.value.ruleset == "sample"
    else:
        assert "Pass StandbyEvent.kind:" in (raised.value.remediation or "")


def _call(kind: StandbyKind, calls: int = 1) -> StandbyEvent:
    return StandbyEvent(_DAY, kind, Decimal(1), calls=calls)


def _call_shares() -> StandbyHourShares:
    """Return the shares of Servizi ambientali, 1.5 x 1.13 and 1.5 x 1.65.

    Returns:
        The shares in force from 2026.
    """
    workday, holiday = (
        TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(value)
                ),
            )
        )
        for value in ("1.695", "2.475")
    )
    return StandbyHourShares(workday=workday, holiday=holiday)


@pytest.mark.parametrize(
    ("kind", "cents"),
    [
        (StandbyKind.HOURS, "1695"),
        (StandbyKind.WORKED_DAY, "1695"),
        (StandbyKind.REST_DAY, "1695"),
        (StandbyKind.HOLIDAY, "2475"),
    ],
)
def test_a_call_is_paid_by_its_day(kind: StandbyKind, cents: str) -> None:
    """Art. 32 h c. 6 on an hour of 1000, whatever the number of calls."""
    ccnl = load_ccnl("igiene-ambientale-utilitalia")
    hourly = HourlyTerms(
        ccnl=ccnl,
        chain=MonthlyPayChain(Decimal(169000), Decimal(0), ()),
        level_code="C1",
    )
    assert call_rate(_call(kind, 2), _call_shares(), hourly) == Decimal(cents)


def test_no_call_and_no_share_are_zero() -> None:
    """Neither reads the hour of the worker, which is not known here."""
    nothing = HourlyTerms()
    assert call_rate(_call(StandbyKind.WEEK, 0), _call_shares(), nothing) == 0
    assert call_rate(_call(StandbyKind.WEEK), None, nothing) == 0


def test_the_calls_of_a_week_ask_for_their_days() -> None:
    """The days of a week differ: the run names what to state."""
    hourly = HourlyTerms(ruleset="sample")
    with pytest.raises(MissingRuleError, match="the event is a week") as raised:
        call_rate(_call(StandbyKind.WEEK), _call_shares(), hourly)
    assert raised.value.as_of == _DAY
    assert raised.value.feature == "standby"
    assert raised.value.ruleset == "sample"
    assert raised.value.remediation == (
        "state the days with calls as standby events of a day"
    )


@pytest.mark.parametrize(
    ("day", "ruleset", "named"),
    [
        (date(2025, 12, 31), "sample", None),
        (_DAY, "ccnl", "Pass StandbyEvent.calls:"),
    ],
    ids=["share-not-yet-in-force", "no-hourly-base"],
)
def test_a_call_that_cannot_be_priced(
    day: date, ruleset: str, named: str | None
) -> None:
    """The error names the feature, and the CCNL when the share is missing."""
    event = StandbyEvent(day, StandbyKind.WORKED_DAY, Decimal(1), calls=1)
    with pytest.raises(MissingRuleError) as raised:
        call_rate(event, _call_shares(), HourlyTerms(ruleset=ruleset))
    assert (raised.value.feature, raised.value.as_of) == ("standby", day)
    if named is None:
        assert raised.value.ruleset == "sample"
    else:
        assert named in (raised.value.remediation or "")
