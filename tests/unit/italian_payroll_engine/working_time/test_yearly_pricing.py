"""Direct checks of the yearly rates added to overtime resolution."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import NightShiftEvent, OvertimeEvent
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time import services
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    WorkKind,
)
from italian_payroll_engine.working_time.overtime.limit.models import AnnualLimits
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.quota.rules import OvertimeExemptQuota
from italian_payroll_engine.working_time.overtime.supplementary.rules import (
    SupplementaryExcess,
)
from italian_payroll_engine.working_time.services import (
    _overtime,
    _priced,
    _with_quota_premium,
    _with_supplementary_excess,
)
from italian_payroll_engine.working_time.supplement.models import (
    SupplementBand,
    SupplementWork,
)
from italian_payroll_engine.working_time.supplement.policies import SupplementPay
from italian_payroll_engine.working_time.tfr.models import SupplementTfr
from italian_payroll_engine.working_time.tfr.rules import TfrShare
from italian_payroll_engine.working_time.types import OvertimeKind

_START = date(2026, 7, 1)
_SOURCE = SourceLocation(
    source_document=SourceDocument(
        document_id="pricing-fixture",
        title="Synthetic pricing rule",
        kind=SourceKind.ALTRO,
    )
)
_PROVENANCE = RuleProvenance(status=ProvenanceStatus.DERIVED, location=_SOURCE)


def _rate(value: str) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=_START,
                valid_until=None,
                value=Decimal(value),
            ),
        )
    )


def _assert_decision(
    decision: CalculationDecision,
    reason: str,
    rule: str,
    amount: str,
    inputs: dict[str, Decimal],
) -> None:
    assert (decision.capability, decision.status, decision.reason_code) == (
        "overtime",
        CalculationStatus.FINAL,
        reason,
    )
    assert (decision.rule, decision.rule_version, decision.source, decision.amount) == (
        f"sample:work_rules.time_supplements.{rule}",
        "2",
        _SOURCE,
        Decimal(amount),
    )
    assert decision.inputs == inputs


@pytest.mark.parametrize(
    ("hours", "fact", "owner"),
    [
        (None, "weekly_hours", "Employment"),
        (20, "weekly_supplementary_hours_before", "OvertimeEvent"),
    ],
)
def test_weekly_excess_missing_facts_keep_the_base_rate(
    hours: int | None, fact: str, owner: str
) -> None:
    """The week crosses into the previous month; do not assume zero hours."""
    event = OvertimeEvent(_START, Decimal(4), kind=OvertimeKind.SUPPLEMENTARY)
    paid = replace(event, hourly_rate=Decimal(10), multiplier=Decimal("1.15"))
    bands = CCNLOvertimeBands(
        supplementary_excess=SupplementaryExcess(
            weekly=True,
            share=Decimal("0.25"),
            rate=_rate("0.18"),
            provenance=_PROVENANCE,
        ),
        agreed_weekly=None if hours is None else Decimal(hours),
    )
    result, decision, issue = _with_supplementary_excess(event, paid, bands)
    assert (result, decision) == (paid, None)
    assert issue is not None
    assert (issue.code, issue.fact) == ("overtime_supplementary_share_unknown", fact)
    assert f"state {owner}.{fact}:" in issue.message


@pytest.mark.parametrize(
    ("before", "annual", "override", "fact", "multiplier", "past", "gross"),
    [
        (None, 200, None, "supplementary_hours_before", "1.10", None, None),
        (97, None, None, "agreed_annual_hours", "1.10", None, None),
        (96, 200, None, None, "1.10", 0, "44.00"),
        (97, 200, None, None, "1.15", 1, "46.00"),
        (97, 200, "1.40", None, "1.40", None, None),
    ],
)
def test_supplementary_excess_decision(
    before: int | None,
    annual: int | None,
    override: str | None,
    fact: str | None,
    multiplier: str,
    past: int | None,
    gross: str | None,
) -> None:
    """The 101st hour takes 30%, replacing 10%: 3 x 11 + 13 = 46."""
    event = OvertimeEvent(
        _START,
        Decimal(4),
        kind=OvertimeKind.SUPPLEMENTARY,
        supplementary_hours_before=None if before is None else Decimal(before),
        agreed_annual_hours=None if annual is None else Decimal(annual),
        multiplier=None if override is None else Decimal(override),
    )
    paid = replace(
        event, hourly_rate=Decimal(10), multiplier=Decimal(override or "1.10")
    )
    bands = CCNLOvertimeBands(
        ruleset="sample",
        version="2",
        supplementary_excess=SupplementaryExcess(
            share=Decimal("0.5"),
            rate=_rate("0.30"),
            provenance=_PROVENANCE,
        ),
    )
    result, decision, issue = _with_supplementary_excess(event, paid, bands)
    assert result == replace(paid, multiplier=Decimal(multiplier))
    if fact is not None:
        assert issue is not None
        assert (issue.code, issue.fact) == (
            "overtime_supplementary_share_unknown",
            fact,
        )
    else:
        assert issue is None
    if past is None:
        assert decision is None
    else:
        assert decision is not None
        assert gross is not None
        _assert_decision(
            decision,
            "part_time_supplementary_excess",
            "supplementary_excess",
            gross,
            {
                "hours": Decimal(4),
                "threshold_hours": Decimal(100),
                "hours_past_threshold": Decimal(past),
                "base_rate": Decimal("0.10"),
                "excess_rate": Decimal("0.30"),
            },
        )


@pytest.mark.parametrize(
    ("before", "shift", "override", "multiplier", "past", "gross"),
    [
        (None, False, None, "1.25", None, None),
        (46, None, None, "1.25", None, None),
        (44, False, None, "1.25", 0, "50.00"),
        (46, False, None, "1.29", 2, "51.60"),
        (46, False, "1.40", "1.40", None, None),
    ],
)
def test_quota_premium_decision(
    before: int | None,
    shift: bool | None,
    override: str | None,
    multiplier: str,
    past: int | None,
    gross: str | None,
) -> None:
    """Two hours over the 48-hour quota add 2 x 10 x 8% to 50.00."""
    event = OvertimeEvent(
        _START,
        Decimal(4),
        in_periodic_shift=shift,
        exempt_quota_hours_before=None if before is None else Decimal(before),
        multiplier=None if override is None else Decimal(override),
    )
    paid = replace(
        event, hourly_rate=Decimal(10), multiplier=Decimal(override or "1.25")
    )
    bands = CCNLOvertimeBands(
        ruleset="sample",
        version="2",
        headcount=200,
        exempt_quota=OvertimeExemptQuota(
            rate=_rate("0.08"),
            quota_hours=40,
            small_firm_quota_hours=48,
            small_firm_headcount=200,
            provenance=_PROVENANCE,
        ),
    )
    result, decision, issue = _with_quota_premium(event, paid, bands)
    assert result == replace(paid, multiplier=Decimal(multiplier))
    if shift is None:
        assert issue is not None
        assert (issue.code, issue.fact) == (
            "overtime_exempt_quota_unknown",
            "in_periodic_shift",
        )
    else:
        assert issue is None
    if past is None:
        assert decision is None
    else:
        assert decision is not None
        assert gross is not None
        assert before is not None
        _assert_decision(
            decision,
            "overtime_exempt_quota_premium",
            "overtime_exempt_quota",
            gross,
            {
                "hours_before": Decimal(before),
                "hours": Decimal(4),
                "quota_hours": Decimal(48),
                "hours_past_quota": Decimal(past),
                "rate": Decimal("0.08"),
            },
        )


@pytest.mark.parametrize("mode", ["fixed_bank", "bank", "absorbed", "cash"])
def test_overtime_uses_election_absorption_and_limits(
    mode: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Two hours at 10 and 25%: 25 cash, 2.50 bank premium, or zero absorbed."""
    fixed = mode == "fixed_bank"
    band = OvertimeBand(
        code="sample",
        description="Synthetic overtime rate",
        kind=TimeSupplementKind.INDENNITA_PER_HOUR
        if fixed
        else TimeSupplementKind.PERCENTAGE,
        rate=_rate("18" if fixed else "0.25"),
        applies_to_kinds=(WorkKind.WEEKDAY,),
        tfr=SupplementTfr.INCLUDED,
    )
    bands = CCNLOvertimeBands(
        bands=(band,),
        bank_share=Decimal("0.50"),
        annual_limits=AnnualLimits(overtime_hours=Decimal(10), provenance=_PROVENANCE),
    )
    hourly = HourlyTerms()
    event = OvertimeEvent(
        _START,
        Decimal(2),
        hourly_rate=None if fixed else Decimal(10),
        banked=mode in {"fixed_bank", "bank"},
        annual_overtime_hours_before=Decimal(9),
    )
    if fixed:
        with pytest.raises(MissingRuleError) as raised:
            _overtime(event, bands, hourly)
        assert (raised.value.as_of, raised.value.feature, raised.value.remediation) == (
            _START,
            "overtime",
            "State the hours with banked=False.",
        )
        return
    absorbed = None
    if mode == "absorbed":
        absorbed = CalculationDecision(
            capability="overtime",
            status=CalculationStatus.FINAL,
            reason_code="overtime_absorbed_by_assignment",
            rule="sample",
            rule_version="2",
            amount=Decimal(0),
        )
        monkeypatch.setattr(
            services, "assignment_absorption", Mock(return_value=(hourly, absorbed))
        )
    result = _overtime(event, bands, hourly)
    if absorbed is not None:
        assert result.event == replace(event, multiplier=Decimal(0))
        assert result.decisions == (absorbed,)
        assert result.issues == ()
        return
    assert [issue.code for issue in result.issues] == ["overtime_annual_limit_passed"]
    if mode == "bank":
        assert result.event == replace(event, multiplier=Decimal("0.125"))
        (premium,) = result.decisions
        assert (premium.reason_code, premium.inputs, premium.amount) == (
            "overtime_bank_premium",
            {"hours": Decimal(2), "premium_share": Decimal("0.50")},
            Decimal("2.50"),
        )
        assert result.tfr == TfrShare(included=Decimal("2.50"))
    else:
        assert result.event == replace(event, multiplier=Decimal("1.25"))
        assert result.tfr == TfrShare(included=Decimal(25))


def test_priced_uses_the_supplement_band_for_tfr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Two hours at 2.75 earn 5.50; the band includes it even if occasional."""
    event = NightShiftEvent(_START, hours=Decimal(2), regular=False)
    band = SupplementBand(
        code="sample",
        description="Synthetic night rate",
        work=SupplementWork.NIGHT,
        rate=_rate("2.75"),
        fixed_per_hour=True,
        hours_paid_apart=False,
        ordinary_tax=True,
        tfr=SupplementTfr.INCLUDED,
        provenance=_PROVENANCE,
    )
    pay = SupplementPay(Decimal("5.50"), band, Decimal("2.75"), Decimal(2), None)
    resolve = Mock(return_value=pay)
    monkeypatch.setattr(services, "resolve_supplement", resolve)
    hourly = HourlyTerms(ruleset="sample", version="2")
    result = _priced(event, CCNLOvertimeBands(), hourly)
    resolve.assert_called_once_with(event, hourly)
    assert result.event == replace(event, supplement_amount=Decimal("5.50"))
    assert result.tfr == TfrShare(included=Decimal("5.50"))
    assert result.ordinary_tax is True
    assert result.issues == ()


def test_a_weekly_limit_asks_for_the_hours_of_the_week() -> None:
    """Without them the base band is paid; 36 hours before, all four take 20%."""
    event = OvertimeEvent(_START, Decimal(4), kind=OvertimeKind.SUPPLEMENTARY)
    paid = replace(event, hourly_rate=Decimal(10), multiplier=Decimal("1.10"))
    bands = CCNLOvertimeBands(
        ruleset="sample",
        version="2",
        supplementary_excess=SupplementaryExcess(
            share=Decimal("0.85"),
            full_time_week=Decimal(40),
            rate=_rate("0.20"),
            provenance=_PROVENANCE,
        ),
    )

    result, decision, issue = _with_supplementary_excess(event, paid, bands)

    assert (result, decision) == (paid, None)
    assert issue is not None
    assert issue.fact == "weekly_hours_before"
    stated = replace(event, weekly_hours_before=Decimal(36))
    result, _, issue = _with_supplementary_excess(stated, paid, bands)
    assert issue is None
    assert result.multiplier == Decimal("1.20")
