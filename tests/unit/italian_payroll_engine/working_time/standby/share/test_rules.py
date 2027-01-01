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
