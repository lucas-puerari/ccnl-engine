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
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import StandbyEvent, StandbyKind
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.standby.share.models import StandbyHourShares
from italian_payroll_engine.working_time.standby.share.rules import share_pay
from tests.mutation.italian_payroll_engine.working_time.standby.test_handlers import (
    _run,
    _standby,
)

_DAY = date(2026, 7, 7)
_ID = "informatica-pmi-unimatica"

pytestmark = pytest.mark.census("informatica-pmi-unimatica")


@pytest.mark.parametrize(
    ("kind", "hours", "rate", "amount"),
    [
        pytest.param(StandbyKind.HOURS, 16, "0.8554", "13.69", id="workday"),
        pytest.param(StandbyKind.HOLIDAY_HOURS, 24, "1.222", "29.33", id="holiday"),
    ],
)
def test_the_hours_are_paid_at_the_share(
    kind: StandbyKind, hours: int, rate: str, amount: str
) -> None:
    """The decision has the share of the hour and no call."""
    result = _run(StandbyEvent(_DAY, kind, Decimal(hours)), level="5", ccnl=_ID)
    (decision,) = (d for d in result.decisions if d.capability == "standby")

    assert _standby(result) == Decimal(amount)
    assert decision.amount == Decimal(amount)
    assert decision.inputs["rate"] == Decimal(rate)
    assert decision.inputs["call_fee"] == 0


@pytest.mark.parametrize(
    "event",
    [
        pytest.param(
            StandbyEvent(_DAY, StandbyKind.WORKED_DAY, Decimal(1)), id="a-day"
        ),
        pytest.param(
            StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(8), calls=1), id="a-call"
        ),
    ],
)
def test_days_and_calls_have_no_pay_of_their_own(event: StandbyEvent) -> None:
    """The work of a call is a SeparateWorkEvent."""
    with pytest.raises(
        MissingRuleError, match="by the hour, and no fee for a call"
    ) as raised:
        _run(event, level="5", ccnl=_ID)

    assert raised.value.feature == "standby"
    assert raised.value.as_of == _DAY
    assert str(raised.value).endswith(
        ": the CCNL pays standby by the hour, and no fee for a call"
    )
    assert raised.value.remediation == (
        "state hours, and the work of a call as a SeparateWorkEvent"
    )


def test_a_ccnl_with_amounts_has_no_hour_of_a_holiday() -> None:
    """Federmeccanica pays the 24 hours of a day."""
    with pytest.raises(MissingRuleError, match="an hour of standby on a holiday"):
        _run(StandbyEvent(_DAY, StandbyKind.HOLIDAY_HOURS, Decimal(8)))


def _shares(start: date) -> StandbyHourShares:
    period = ValidityPeriod(valid_from=start, valid_until=None, value=Decimal("0.07"))
    series = TimeSeries(periods=(period,))
    return StandbyHourShares(workday=series, holiday=series)


@pytest.mark.parametrize(
    ("start", "ruleset"),
    [
        pytest.param(date(2027, 1, 1), "sample", id="share-not-yet-in-force"),
        pytest.param(date(2026, 1, 1), "ccnl", id="no-hourly-base"),
    ],
)
def test_what_cannot_be_read_is_a_missing_standby_rule(
    start: date, ruleset: str
) -> None:
    """The error names the feature, and the CCNL when the share is missing."""
    hourly = HourlyTerms(ruleset=ruleset)
    event = StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(8))

    with pytest.raises(MissingRuleError) as raised:
        share_pay(event, _shares(start), hourly)

    assert (raised.value.feature, raised.value.as_of) == ("standby", _DAY)
    if ruleset == "sample":
        assert raised.value.ruleset == "sample"
    else:
        assert "Pass StandbyEvent.kind:" in (raised.value.remediation or "")
