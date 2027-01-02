"""Overtime multiplier: the caller's value prevails, else the CCNL band.

Expected amounts are ``hours x hourly_rate x multiplier`` rounded to cents,
with the multiplier ``1 + band`` read from the CCNL data:
metalmeccanico-federmeccanica (sez. quarta, titolo III, art. 7, lavoro non a
turni) OT_DIURNO 0.25 for the first two hours, OT_DIURNO_EXTRA 0.30 beyond,
OT_NOTTURNO 0.50; commercio-confcommercio (art. 149) OT_DIURNO 0.15 up to 48
weekly hours and OT_DIURNO_EXTRA 0.20 beyond.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.event.standard.handlers import (
    _standard_event_gross,
)
from italian_payroll_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    WorkKind,
)
from italian_payroll_engine.working_time.overtime.policies import (
    CALLER_MULTIPLIER_DIFFERS,
    TIER_NOT_APPLIED,
    CCNLOvertimeBands,
    OvertimeRate,
    overtime_issues,
    resolve_overtime_rate,
)

_DAY = date(2026, 3, 10)
_METAL = "metalmeccanico-federmeccanica"
_RATE = Decimal("15.00")


def _overtime(
    multiplier: Decimal | None = None, kind: OvertimeKind = OvertimeKind.WEEKDAY
) -> OvertimeEvent:
    return OvertimeEvent(_DAY, Decimal(10), _RATE, multiplier, kind)


def test_supplementary_night_falls_back_without_its_own_band() -> None:
    """Autoscuole has only supplementary bands; night uses the same first tier."""
    bands = CCNLOvertimeBands.of(load_ccnl("autoscuole-unasca"), 2026)
    day = OvertimeEvent(date(2026, 3, 10), Decimal(1), kind=OvertimeKind.SUPPLEMENTARY)
    night = replace(day, kind=OvertimeKind.SUPPLEMENTARY_NIGHT)
    plain = resolve_overtime_rate(day, bands)
    fallback = resolve_overtime_rate(night, bands)
    assert fallback.multiplier == plain.multiplier
    assert fallback.band == plain.band


def test_bands_that_give_no_multiplier_fail_closed() -> None:
    """A tier past 48 weekly hours alone gives no multiplier."""
    bands = CCNLOvertimeBands.of(load_ccnl("impianti-sportivi-sport"), 2026)
    tiers = tuple(b for b in bands.bands if b.hour_threshold_per_week is not None)
    with pytest.raises(MissingRuleError, match="no first-tier percentage"):
        resolve_overtime_rate(
            _overtime(kind=OvertimeKind.WEEKDAY), replace(bands, bands=tiers)
        )


def test_band_not_in_force_on_the_event_date_fails_closed() -> None:
    """Metalmeccanico bands start in 2021: a 2020 event has no band."""
    bands = CCNLOvertimeBands.of(load_ccnl(_METAL), 2020)
    event = OvertimeEvent(date(2020, 3, 10), Decimal(1), _RATE)
    with pytest.raises(MissingRuleError) as raised:
        resolve_overtime_rate(event, bands)
    error = raised.value
    assert (error.as_of, error.feature, error.remediation) == (
        date(2020, 3, 10),
        "overtime",
        "Pass OvertimeEvent.multiplier.",
    )
    assert error.detail.endswith(
        "in force on that date; D.Lgs. 66/2003 art. 5 leaves the rate to the CCNL"
    )


@pytest.mark.parametrize("mode", ["caller", "percentage", "fixed"])
def test_resolve_overtime_rate_prefers_caller_then_percentage(mode: str) -> None:
    """The fixed hourly alternative is used only without a percentage band."""
    bands = CCNLOvertimeBands.of(load_ccnl("commercio-confcommercio"), 2026, "4")
    base = next(b for b in bands.bands if b.code == "OT_DIURNO")
    fixed = base.model_copy(update={"kind": TimeSupplementKind.INDENNITA_PER_HOUR})
    if mode == "fixed":
        found = resolve_overtime_rate(_overtime(), replace(bands, bands=(fixed,)))
        assert found == OvertimeRate(
            Decimal(1), True, fixed, hourly_amount=Decimal("0.15")
        )
    else:
        caller = Decimal("1.10") if mode == "caller" else None
        found = resolve_overtime_rate(
            _overtime(caller), replace(bands, bands=(fixed, base))
        )
        assert found == OvertimeRate(
            caller or Decimal("1.15"), caller is None, base, Decimal("0.15")
        )
        assert found.derived is (caller is None)


@pytest.mark.parametrize(
    ("caller", "code", "cause"),
    [
        (None, TIER_NOT_APPLIED, IssueCause.RULE),
        ("1.20", None, None),
        ("0.85", CALLER_MULTIPLIER_DIFFERS, IssueCause.CONDITION),
    ],
)
def test_overtime_issues_report_unapplied_or_mismatched_tiers(
    caller: str | None,
    code: str | None,
    cause: IssueCause | None,
) -> None:
    """A 20% tier matches 1.20, not a 15% discount; name both skipped tiers."""
    bands = CCNLOvertimeBands.of(load_ccnl("commercio-confcommercio"), 2026, "4")
    base = next(b for b in bands.bands if b.code == "OT_DIURNO")
    tier = next(b for b in bands.bands if b.code == "OT_DIURNO_EXTRA")
    later = tier.model_copy(update={"code": "LATER"})
    stated = Decimal(caller) if caller is not None else None
    rate = OvertimeRate(
        stated or Decimal("1.15"),
        stated is None,
        base,
        Decimal("0.15"),
        (
            (tier, Decimal("0.20")),
            (later, Decimal("0.35")),
        ),
    )
    issues = overtime_issues(_overtime(stated), rate)
    if code is None:
        assert issues == ()
        return
    (issue,) = issues
    assert (issue.code, issue.status, issue.capability, issue.cause) == (
        code,
        CalculationStatus.PROVISIONAL,
        "overtime",
        cause,
    )
    assert "overtime on 2026-03-10:" in issue.message
    if caller is None:
        assert "OT_DIURNO_EXTRA (1.20), LATER (1.35)" in issue.message


def test_bands_of_a_ccnl_without_ruleset_cite_its_slug() -> None:
    """Without a ruleset the rule is cited by slug and competence year."""
    ccnl = load_ccnl(_METAL).model_copy(update={"ruleset": None})
    bands = CCNLOvertimeBands.of(ccnl, 2026)
    assert (bands.ruleset, bands.version) == (
        "ccnl/metalmeccanico-federmeccanica",
        "2026",
    )


def test_ccnl_without_work_rules_has_no_bands() -> None:
    """A CCNL with no work rules block has no overtime band."""
    ccnl = load_ccnl(_METAL).model_copy(update={"work_rules": None})
    assert CCNLOvertimeBands.of(ccnl, 2026).bands == ()


def test_gross_needs_a_resolved_multiplier() -> None:
    """The gross of an overtime event is computed only once it has a multiplier."""
    with pytest.raises(ValueError, match="must be resolved"):
        _standard_event_gross(_overtime())


@pytest.mark.parametrize(
    "event",
    [
        OvertimeEvent(date(2026, 3, 10), Decimal(2), multiplier=Decimal("1.25")),
        NightShiftEvent(date(2026, 3, 10), hours=Decimal(2)),
        AbsenceEvent(date(2026, 3, 10), Decimal(2)),
    ],
    ids=["overtime_rate", "supplement", "absence_rate"],
)
def test_gross_needs_every_value_resolved(
    event: OvertimeEvent | NightShiftEvent | AbsenceEvent,
) -> None:
    """A rate or supplement left to the CCNL must be resolved first."""
    with pytest.raises(ValueError, match="must be resolved"):
        _standard_event_gross(event)


@pytest.mark.parametrize(
    ("kind", "flags", "multiplier"),
    [
        (OvertimeKind.MULTIWEEK, {}, "0.20"),
        (OvertimeKind.MULTIWEEK, {"multiweek_hour_paid": True}, "1.20"),
        (OvertimeKind.WEEKDAY, {}, "1.20"),
        (OvertimeKind.WEEKDAY, {"hour_paid": False}, "0.20"),
        (
            OvertimeKind.WEEKDAY,
            {"hour_paid": False, "multiweek_hour_paid": True},
            "0.20",
        ),
    ],
    ids=["in-the-pay", "beyond-it", "overtime", "premium-alone", "not-a-schedule"],
)
def test_the_hour_of_a_schedule_is_paid_when_it_is_beyond_the_pay(
    kind: OvertimeKind, flags: dict[str, bool], multiplier: str
) -> None:
    """Mobilità art. 28.3.2: the hours beyond the month take the hour and 20%."""
    bands = CCNLOvertimeBands.of(load_ccnl(_METAL), 2026)
    rate = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal("0.20")
            ),
        )
    )
    band = OvertimeBand(
        code="X",
        description="x",
        kind=TimeSupplementKind.PERCENTAGE,
        rate=rate,
        applies_to_kinds=(WorkKind(kind.value),),
        **flags,  # type: ignore[arg-type]
    )

    found = resolve_overtime_rate(_overtime(kind=kind), replace(bands, bands=(band,)))

    assert found.multiplier == Decimal(multiplier)
