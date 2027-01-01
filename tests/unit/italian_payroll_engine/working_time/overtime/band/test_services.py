"""The record of a multiplier derived from a CCNL overtime band."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    WorkKind,
)
from italian_payroll_engine.working_time.overtime.band.services import band_decision
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import (
    resolve_overtime_rate,
)

_DAY = date(2026, 3, 10)


def _band(
    premium: Decimal = Decimal("0.25"),
    *,
    code: str = "OT",
    weekly_threshold: Decimal | None = None,
    provenance: RuleProvenance | None = None,
) -> OvertimeBand:
    period = ValidityPeriod(
        valid_from=date(2020, 1, 1), valid_until=None, value=premium
    )
    return OvertimeBand(
        code=code,
        description="weekday",
        kind=TimeSupplementKind.PERCENTAGE,
        rate=TimeSeries(periods=(period,)),
        applies_to_kinds=(WorkKind.WEEKDAY,),
        hour_threshold_per_week=weekly_threshold,
        provenance=provenance,
    )


def _weekly_bands() -> CCNLOvertimeBands:
    return CCNLOvertimeBands((
        _band(),
        _band(Decimal("0.50"), code="OT2", weekly_threshold=Decimal(40)),
    ))


def _decision(
    event: OvertimeEvent, bands: CCNLOvertimeBands, amount: Decimal
) -> CalculationDecision:
    decision = band_decision(event, resolve_overtime_rate(event, bands), bands, amount)
    assert decision is not None
    return decision


@pytest.mark.parametrize("premium", [Decimal("0.25"), Decimal(0)])
def test_the_record_shows_the_inputs_of_the_applied_band(premium: Decimal) -> None:
    """Two weekday hours use the OT supplement, including a zero premium."""
    multiplier = Decimal(1) + premium
    event = OvertimeEvent(_DAY, Decimal(2), Decimal(10))
    decision = _decision(event, CCNLOvertimeBands((_band(premium),)), 20 * multiplier)

    assert decision.inputs["kind"] == "weekday"
    assert decision.inputs["band_code"] == "OT"
    assert decision.inputs["band_supplement"] == premium
    assert decision.inputs["multiplier"] == multiplier
    assert decision.inputs["hours"] == Decimal(2)


@pytest.mark.parametrize(
    ("stated", "shown"), [(Decimal(10), Decimal(10)), (None, "not_stated")]
)
def test_the_record_shows_the_hourly_rate_when_stated(
    stated: Decimal | None, shown: Decimal | str
) -> None:
    """The caller's hour, or a mark that it was not given."""
    event = OvertimeEvent(_DAY, Decimal(2), stated)
    assert (
        _decision(event, CCNLOvertimeBands((_band(),)), Decimal(25)).inputs[
            "hourly_rate"
        ]
        == shown
    )


def test_the_record_preserves_the_paid_amount() -> None:
    """Two hours at EUR 10 with a 25% premium give a EUR 25 decision."""
    event = OvertimeEvent(_DAY, Decimal(2), Decimal(10))
    gross = Decimal(2) * Decimal(10) * Decimal("1.25")
    assert _decision(event, CCNLOvertimeBands((_band(),)), gross).amount == gross


def test_caller_multiplier_does_not_create_a_band_decision() -> None:
    """An explicit multiplier takes precedence over an applicable CCNL band."""
    event = OvertimeEvent(_DAY, Decimal(2), Decimal(10), multiplier=Decimal("1.50"))
    bands = CCNLOvertimeBands((_band(),))

    assert (
        band_decision(event, resolve_overtime_rate(event, bands), bands, Decimal(30))
        is None
    )


def test_the_overtime_record_cites_the_applied_band() -> None:
    """The overtime decision identifies the band's clause in the ruleset."""
    clause = SourceLocation(
        source_document=SourceDocument(
            document_id="test-agreement", title="Test agreement", kind=SourceKind.CNEL
        ),
        section="Article 7",
    )
    provenance = RuleProvenance(status=ProvenanceStatus.DERIVED, location=clause)
    bands = CCNLOvertimeBands(
        (_band(provenance=provenance),), ruleset="ccnl/test", version="2026"
    )
    event = OvertimeEvent(_DAY, Decimal(2), Decimal(10))
    decision = _decision(event, bands, Decimal(25))

    assert decision.capability == "overtime"
    assert decision.rule == "ccnl/test:work_rules.time_supplements.overtime_bands[OT]"
    assert decision.rule_version == "2026"
    assert decision.source == clause


@pytest.mark.parametrize(
    ("weekly_hours_before", "amount", "status"),
    [
        (None, Decimal(25), CalculationStatus.PROVISIONAL),
        (Decimal(39), Decimal("27.50"), CalculationStatus.FINAL),
    ],
)
def test_the_record_is_provisional_only_if_a_tier_is_unresolved(
    weekly_hours_before: Decimal | None, amount: Decimal, status: CalculationStatus
) -> None:
    """A weekly threshold can only be applied when the earlier hours are known."""
    event = OvertimeEvent(
        _DAY, Decimal(2), Decimal(10), weekly_hours_before=weekly_hours_before
    )
    assert _decision(event, _weekly_bands(), amount).status is status


def test_the_record_shows_each_applied_hour_tier_in_order() -> None:
    """From hour 39 to 41, one hour earns 25% extra and one earns 50% extra."""
    event = OvertimeEvent(
        _DAY, Decimal(2), Decimal(10), weekly_hours_before=Decimal(39)
    )
    gross = Decimal(10) * (Decimal("1.25") + Decimal("1.50"))
    tiers = _decision(event, _weekly_bands(), gross).inputs["hour_tiers"]

    assert isinstance(tiers, str)
    assert tiers.startswith("OT: 1h at 1.25")
    assert tiers.endswith("OT2: 1h at 1.50")
