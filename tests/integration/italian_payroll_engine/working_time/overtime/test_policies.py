"""Overtime multiplier: the caller's value prevails, else the CCNL band.

Expected amounts are ``hours x hourly_rate x multiplier`` rounded to cents,
with the multiplier ``1 + band`` read from the CCNL data:
metalmeccanico-federmeccanica (sez. quarta, titolo III, art. 7, lavoro non a
turni) OT_DIURNO 0.25 for the first two hours, OT_DIURNO_EXTRA 0.30 beyond,
OT_NOTTURNO 0.50; commercio-confcommercio (art. 149) OT_DIURNO 0.15 up to 48
weekly hours and OT_DIURNO_EXTRA 0.20 beyond.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import (
    CalculationStatus,
    DecisionOrigin,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import (
    OvertimeEvent,
    OvertimeKind,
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
from italian_payroll_engine.working_time.overtime.policies import (
    CALLER_MULTIPLIER_DIFFERS,
    CCNL_BAND_APPLIED,
    TIER_NOT_APPLIED,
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
