"""Standby paid as a share of the hour, and by the day of residence.

Informatica PMI art. 98: 7% of the normal hour on a working day and 10% on a
holiday.  Level 5, July 2026: 2,065.18 / 169 = 12.22 an hour; 16 hours at 7%
are 13.69 and 24 of a holiday at 10% are 29.33.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.handlers import FringeThreshold
from italian_payroll_engine.events import StandbyEvent, StandbyKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.period.step.input.terms.services import (
    event_hourly_terms,
)
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.standby.handlers import (
    StandbyTerms,
    _handle_standby,
)
from italian_payroll_engine.working_time.standby.models import StandbyRules
from italian_payroll_engine.working_time.standby.share.models import StandbyHourShares
from tests.unit.italian_payroll_engine.builders import run_context
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 7, 7)
_SOURCE = SourceLocation(
    source_document=SourceDocument(
        document_id="standby-fixture", title="Rule", kind=SourceKind.ALTRO
    )
)


def _constant(value: str) -> TimeSeries:
    period = ValidityPeriod(
        valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(value)
    )
    return TimeSeries(periods=(period,))


def _ctx(rules: StandbyRules, hourly: HourlyTerms) -> _EventHandlerCtx:
    ctx = event_context(
        CompetencePeriod(year=2026, month=7),
        date(2026, 7, 27),
        bundled_policies(),
        PolicyContext(year=2026, as_of=_DAY),
        FringeThreshold(Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"),
    )
    terms = StandbyTerms(rules, "5", "sample", "v2")
    return replace(ctx, evt_id="standby", standby=terms, hourly=hourly)


@pytest.fixture(scope="module")
def hourly() -> HourlyTerms:
    """Give the hourly terms of a level 5 of Informatica PMI in July.

    Returns:
        The terms the share is taken of.
    """
    context = run_context("informatica-pmi-unimatica", "5", month=7)
    return event_hourly_terms(context)


@pytest.mark.parametrize(
    ("kind", "hours", "gross"),
    [(StandbyKind.HOURS, 16, "13.69"), (StandbyKind.HOLIDAY_HOURS, 24, "29.33")],
)
def test_the_hours_are_paid_a_share_of_the_normal_hour(
    hourly: HourlyTerms, kind: StandbyKind, hours: int, gross: str
) -> None:
    """Each kind of hour has its share, and no fee for a call is added."""
    rules = StandbyRules(
        hour_shares=StandbyHourShares(
            workday=_constant("0.07"), holiday=_constant("0.10")
        ),
        in_tfr_base=True,
    )

    effect = _handle_standby(
        StandbyEvent(_DAY, kind, Decimal(hours)), _ctx(rules, hourly)
    )

    assert effect.items[0].amount == Decimal(gross)
    assert effect.inps_delta == effect.tfr_delta == Decimal(gross)
    assert effect.decisions[0].inputs["call_fee"] == Decimal(0)


@pytest.mark.parametrize(
    "event",
    [
        StandbyEvent(_DAY, StandbyKind.REST_DAY, Decimal(1)),
        StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(8), 1),
    ],
    ids=["a-day", "with-a-call"],
)
def test_a_share_of_the_hour_pays_hours_alone(
    hourly: HourlyTerms, event: StandbyEvent
) -> None:
    """Days and calls are paid through the hours and the work done."""
    rules = StandbyRules(
        hour_shares=StandbyHourShares(
            workday=_constant("0.07"), holiday=_constant("0.10")
        ),
        in_tfr_base=True,
    )

    with pytest.raises(MissingRuleError, match="pays standby by the hour") as error:
        _handle_standby(event, _ctx(rules, hourly))

    assert error.value.ruleset == hourly.ruleset
    assert error.value.remediation == (
        "state hours, and the work of a call as a SeparateWorkEvent"
    )


def test_a_day_of_residence_is_flat_and_cites_its_own_clause(
    hourly: HourlyTerms,
) -> None:
    """Two days at 25.00, from the clause of the residential standby."""
    provenance = RuleProvenance(status=ProvenanceStatus.DERIVED, location=_SOURCE)
    rules = StandbyRules(
        turn_rate=_constant("30"),
        turn_hours=Decimal(6),
        residential_day_rate=_constant("25"),
        residential_provenance=provenance,
        in_tfr_base=False,
    )
    event = StandbyEvent(_DAY, StandbyKind.RESIDENTIAL_DAY, Decimal(2))

    effect = _handle_standby(event, _ctx(rules, hourly))

    (decision,) = effect.decisions
    assert decision.amount == Decimal("50.00")
    assert decision.source == _SOURCE
    assert effect.tfr_delta == Decimal(0)
