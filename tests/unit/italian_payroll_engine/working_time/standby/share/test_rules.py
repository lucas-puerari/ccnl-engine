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
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import StandbyEvent, StandbyKind
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.period.step.input.terms.services import (
    event_hourly_terms,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.standby.share.models import StandbyHourShares
from italian_payroll_engine.working_time.standby.share.rules import share_pay
from tests.unit.italian_payroll_engine.builders import run_context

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


def _pharmacy(hours: int | None = None) -> HourlyTerms:
    week = None if hours is None else WeeklyHours(Decimal(hours))
    full = None if hours is None else WeeklyHours(Decimal(40))
    return event_hourly_terms(
        run_context(
            "farmacie-private-h121",
            "4",
            month=7,
            weekly_hours=week,
            full_time_weekly_hours=full,
        )
    )


@pytest.mark.parametrize(
    ("hours", "quantity", "rate", "pay"),
    [
        (None, 1, "154.275", "154.28"),
        (None, 2, "154.275", "308.55"),
        (20, 1, "77.1375", "77.14"),
    ],
    ids=["full-time", "two-months", "half-time"],
)
def test_a_month_is_paid_a_share_of_the_monthly_pay(
    hours: int | None, quantity: int, rate: str, pay: str
) -> None:
    """Farmacie art. 20: 10% of 1,542.75, at the hours of the worker."""
    shares = load_ccnl("farmacie-private-h121").work_rules
    assert shares is not None
    assert shares.standby_rules is not None
    assert shares.standby_rules.hour_shares is not None
    event = StandbyEvent(_DAY, StandbyKind.MONTH, Decimal(quantity))

    paid = share_pay(event, shares.standby_rules.hour_shares, _pharmacy(hours))

    assert paid == (Decimal(rate), Decimal(pay))


@pytest.mark.parametrize(
    ("month", "message", "remediation"),
    [
        (
            False,
            "the CCNL pays standby by the hour, and no fee for a call",
            "state hours, and the work of a call as a SeparateWorkEvent",
        ),
        (
            True,
            "standby is paid by the hour or the month, without the fee of a call",
            "state hours or a month, and the fee of a call as a BonusEvent",
        ),
    ],
    ids=["hours", "hours-or-month"],
)
def test_the_fee_of_a_call_is_not_computed(
    month: bool, message: str, remediation: str
) -> None:
    """The caller is told the units the CCNL pays and how to state the call."""
    shares = _shares(date(2026, 1, 1))
    if month:
        shares = shares.model_copy(update={"month": shares.workday})
    event = StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(8), 1)

    with pytest.raises(MissingRuleError) as raised:
        share_pay(event, shares, HourlyTerms(ruleset="sample"))

    error = raised.value
    assert (error.detail, error.remediation) == (message, remediation)
    assert (error.feature, error.ruleset, error.as_of) == ("standby", "sample", _DAY)


def test_a_ccnl_without_a_monthly_share_pays_no_month() -> None:
    """Unimatica has the hours alone."""
    event = StandbyEvent(_DAY, StandbyKind.MONTH, Decimal(1))

    with pytest.raises(MissingRuleError, match="by the hour, and no fee"):
        share_pay(event, _shares(date(2026, 1, 1)), HourlyTerms(ruleset="sample"))
