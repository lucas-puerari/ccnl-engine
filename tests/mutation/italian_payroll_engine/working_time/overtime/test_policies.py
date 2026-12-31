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
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationStatus,
    DecisionOrigin,
    IssueCause,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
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
from italian_payroll_engine.inputs import InailCoverage, NoPensionFund, WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.models import TimeSupplementKind
from italian_payroll_engine.working_time.overtime.policies import (
    CALLER_MULTIPLIER_DIFFERS,
    CCNL_BAND_APPLIED,
    TIER_NOT_APPLIED,
    CCNLOvertimeBands,
    OvertimeRate,
    overtime_issues,
    resolve_overtime_rate,
)
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.integration.italian_payroll_engine.period.degraded import (
    DEGRADED,
    DegradedRepository,
    without_overtime_bands,
)
from tests.integration.italian_payroll_engine.surtax.residence.builders import (
    COMUNE_BELFIORE,
    REGIONE,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 10)
_METAL = "metalmeccanico-federmeccanica"
_RATE = Decimal("15.00")
#: Hired on 1 March: the March run is the first, opened by the zero state.
_HIRED = EmploymentPeriod(date(2026, 3, 1))


def _overtime(
    multiplier: Decimal | None = None, kind: OvertimeKind = OvertimeKind.WEEKDAY
) -> OvertimeEvent:
    return OvertimeEvent(_DAY, Decimal(10), _RATE, multiplier, kind)


def _run(
    event: OvertimeEvent,
    slug: str = _METAL,
    level: str = "C3",
    month: int = 3,
    repo: KnowledgeRepository | None = None,
) -> PeriodResult:
    """Return the March 2026 run with ``event``, the renewal regime waived.

    Returns:
        The run, whose issues are those of the overtime only.
    """
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                inail_rate=InailCoverage.NOT_APPLICABLE,
                provincial_pay_element=False,
                headcount=Headcount(50),
                patron_saint_day="06-24",
            ),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id=slug,
            level_code=level,
            category=WorkerCategory.IMPIEGATO if slug == _METAL else None,
            roles=frozenset() if slug == _METAL else None,
            seniority=new_hire(),
            tfr_treasury_fund=False,
            pension_fund=NoPensionFund(),
            events=(event,),
            employment_period=_HIRED,
            current_year=employment_only(),
            regione=REGIONE,
            comune_belfiore=COMUNE_BELFIORE,
            prior_year=RENEWAL_WAIVED,
        ),
        repo=repo or bundled_repository(),
        resolver=bundled_policies(),
    )


def _overtime_paid(result: PeriodResult) -> Decimal:
    (item,) = (i for i in result.pay_items if i.kind == "overtime_earning")
    return item.amount


def _codes(result: PeriodResult) -> list[str]:
    return [issue.code for issue in result.issues]


def test_no_multiplier_takes_the_ccnl_band() -> None:
    """Night: 10 h x 15.00 x (1 + 0.50) = 225.00, an engine decision."""
    result = _run(_overtime(kind=OvertimeKind.NIGHT))
    assert _overtime_paid(result) == Decimal("225.00")
    (band,) = (d for d in result.decisions if d.reason_code == CCNL_BAND_APPLIED)
    assert band.origin is DecisionOrigin.ENGINE
    assert band.status is CalculationStatus.FINAL
    assert band.inputs["band_code"] == "OT_NOTTURNO"
    assert band.inputs["multiplier"] == Decimal("1.50")
    assert band.rule.endswith("overtime_bands[OT_NOTTURNO]")
    assert band.source is not None
    (caller,) = (
        d
        for d in result.decisions
        if d.capability == "overtime" and d.origin is DecisionOrigin.CALLER_SUPPLIED
    )
    assert caller.inputs["fields"] == "hourly_rate"
    assert "caller_supplement" not in caller.inputs
    assert (
        result.capability_report.rule_sources["overtime"] is ProvenanceStatus.VERIFIED
    )
    assert _codes(result) == ["overtime_shift_status_unknown"]


def test_weekday_hours_split_at_the_daily_tier() -> None:
    """Weekday: 2 h x 15.00 x 1.25 + 8 h x 15.00 x 1.30 = 193.50."""
    result = _run(_overtime())
    assert _overtime_paid(result) == Decimal("193.50")
    assert not _codes(result)
    (band,) = (d for d in result.decisions if d.reason_code == CCNL_BAND_APPLIED)
    assert band.status is CalculationStatus.FINAL
    assert band.inputs["hour_tiers"] == (
        "OT_DIURNO: 2h at 1.25, OT_DIURNO_EXTRA: 8h at 1.30"
    )


def test_explicit_multiplier_equal_to_the_band_raises_no_issue() -> None:
    """A caller 1.25 matches OT_DIURNO: caller-supplied, no difference."""
    result = _run(_overtime(Decimal("1.25")))
    assert _overtime_paid(result) == Decimal("187.50")
    assert not _codes(result)
    assert not [d for d in result.decisions if d.reason_code == CCNL_BAND_APPLIED]


def test_explicit_multiplier_different_from_the_band_prevails() -> None:
    """A caller 1.40 is applied (210.00) and reported against the bands."""
    result = _run(_overtime(Decimal("1.40")))
    assert _overtime_paid(result) == Decimal("210.00")
    (issue,) = (i for i in result.issues if i.code == CALLER_MULTIPLIER_DIFFERS)
    assert issue.status is CalculationStatus.PROVISIONAL
    assert "1.40" in issue.message
    assert "OT_DIURNO 1.25" in issue.message
    assert "OT_DIURNO_EXTRA 1.30" in issue.message
    assert result.assurance.calculation is CalculationStatus.PROVISIONAL


_NO_BANDS = DegradedRepository(without_overtime_bands)


def test_supplementary_night_falls_back_without_its_own_band() -> None:
    """Autoscuole has only supplementary bands; night uses the same first tier."""
    bands = CCNLOvertimeBands.of(load_ccnl("autoscuole-unasca"), 2026)
    day = OvertimeEvent(date(2026, 3, 10), Decimal(1), kind=OvertimeKind.SUPPLEMENTARY)
    night = replace(day, kind=OvertimeKind.SUPPLEMENTARY_NIGHT)
    plain = resolve_overtime_rate(day, bands)
    fallback = resolve_overtime_rate(night, bands)
    assert fallback.multiplier == plain.multiplier
    assert fallback.band == plain.band


def test_no_band_and_no_multiplier_is_rejected() -> None:
    """A CCNL with no overtime band gives no multiplier: fail closed."""
    with pytest.raises(MissingRuleError, match="leaves the rate to the CCNL"):
        _run(_overtime(), DEGRADED, "1", repo=_NO_BANDS)


def test_no_band_with_explicit_multiplier_has_nothing_to_compare() -> None:
    """Without a CCNL band the caller multiplier is applied with no issue."""
    result = _run(_overtime(Decimal("1.30")), DEGRADED, "1", repo=_NO_BANDS)
    assert _overtime_paid(result) == Decimal("195.00")
    assert CALLER_MULTIPLIER_DIFFERS not in _codes(result)


def test_tiered_bands_apply_the_first_tier_provisionally() -> None:
    """Commercio: 15% applied to every hour, the 20% tier reported."""
    result = _run(_overtime(), "commercio-confcommercio", "4")
    assert _overtime_paid(result) == Decimal("172.50")
    (issue,) = (i for i in result.issues if i.code == TIER_NOT_APPLIED)
    assert "OT_DIURNO_EXTRA (1.20)" in issue.message
    (band,) = (d for d in result.decisions if d.reason_code == CCNL_BAND_APPLIED)
    assert band.status is CalculationStatus.PROVISIONAL


def test_explicit_multiplier_matching_a_higher_tier_raises_no_issue() -> None:
    """A caller 1.20 is the commercio OT_DIURNO_EXTRA tier: no difference."""
    result = _run(_overtime(Decimal("1.20")), "commercio-confcommercio", "4")
    assert CALLER_MULTIPLIER_DIFFERS not in _codes(result)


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
