"""Yearly limits of the overtime and of the elastic hours, as notices.

Edilizia ANCE art. 19 (testo coordinato 2025, p. 20): 250 overtime hours a
year, 150 of them with the worker's consent, so past the first 100; art. 78
(p. 70): elastic hours up to 30% of the normal annual part-time hours, 312
of 1040.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.overtime.limit.models import AnnualLimits
from italian_payroll_engine.working_time.overtime.limit.rules import (
    CONSENT_NEEDED,
    ELASTIC_LIMIT_PASSED,
    OVERTIME_LIMIT_PASSED,
    SUPPLEMENTARY_LIMIT_PASSED,
    limit_notices,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 10)
_ELASTIC = OvertimeKind.ELASTIC_INCREASE


def _ance() -> AnnualLimits:
    rules = load_ccnl("edilizia-ance").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    limits = rules.time_supplements.annual_limits
    assert limits is not None
    return limits


def _overtime(
    before: Decimal | None, kind: OvertimeKind = OvertimeKind.WEEKDAY
) -> OvertimeEvent:
    return OvertimeEvent(
        _DAY, hours=Decimal(10), kind=kind, annual_overtime_hours_before=before
    )


def _codes(event: OvertimeEvent, limits: AnnualLimits | None) -> list[str]:
    return [i.code for i in limit_notices(event, limits)]


@pytest.mark.census("edilizia-ance")
def test_the_ance_limits_come_from_the_2025_text() -> None:
    """250 hours, 150 with consent, 30% of the part-time hours."""
    limits = _ance()
    assert (limits.overtime_hours, limits.consent_hours, limits.elastic_share) == (
        Decimal(250),
        Decimal(150),
        Decimal("0.30"),
    )
    assert limits.provenance.location is not None
    assert limits.provenance.location.page == "20, 70"


@pytest.mark.parametrize(
    ("before", "codes"),
    [
        (Decimal(90), []),
        (Decimal(91), [CONSENT_NEEDED]),
        (Decimal(240), [CONSENT_NEEDED]),
        (Decimal(241), [OVERTIME_LIMIT_PASSED]),
        (None, []),
    ],
)
def test_overtime_past_100_needs_consent_and_past_250_the_limit(
    before: Decimal | None, codes: list[str]
) -> None:
    """Ten hours ending at 100 or 250 are within; one more passes."""
    assert _codes(_overtime(before), _ance()) == codes


def test_other_kinds_and_ccnl_without_limits_have_no_notice() -> None:
    """Supplementary hours are not overtime; a CCNL without limits checks none."""
    late = Decimal(300)
    assert _codes(_overtime(late, OvertimeKind.SUPPLEMENTARY), _ance()) == []
    assert _codes(_overtime(late), None) == []
    elastic_only = AnnualLimits(
        elastic_share=Decimal("0.3"),
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    assert _codes(_overtime(late), elastic_only) == []


def _elastic(
    before: Decimal | None, annual: Decimal | None = Decimal(1040)
) -> OvertimeEvent:
    return OvertimeEvent(
        _DAY,
        hours=Decimal(10),
        kind=_ELASTIC,
        yearly_overtime_hours_before=before,
        agreed_annual_hours=annual,
    )


@pytest.mark.parametrize(
    ("event", "codes"),
    [
        (_elastic(Decimal(302)), []),
        (_elastic(Decimal(303)), [ELASTIC_LIMIT_PASSED]),
        (_elastic(None), []),
        (_elastic(Decimal(400), None), []),
    ],
)
def test_elastic_hours_past_30_percent(event: OvertimeEvent, codes: list[str]) -> None:
    """312 of 1040 agreed hours: 302 + 10 is within, 303 + 10 passes."""
    assert _codes(event, _ance()) == codes


def test_a_ccnl_without_the_elastic_share_checks_no_elastic_hours() -> None:
    """Only the overtime limit: elastic hours have no notice."""
    limits = AnnualLimits(
        overtime_hours=Decimal(250),
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    assert _codes(_elastic(Decimal(900)), limits) == []


@pytest.mark.parametrize(
    ("overtime", "consent"),
    [(None, Decimal(10)), (Decimal(100), Decimal(150))],
)
def test_consent_hours_must_sit_within_the_limit(
    overtime: Decimal | None, consent: Decimal
) -> None:
    """Consent hours without a limit, or above it, are rejected."""
    with pytest.raises(ValueError, match="consent_hours"):
        AnnualLimits(
            overtime_hours=overtime,
            consent_hours=consent,
            provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
        )


def test_a_run_past_the_limit_pays_the_hours_with_a_final_notice() -> None:
    """The overtime is paid the same; the notice blocks nothing."""

    def run(before: Decimal | None) -> PeriodResult:
        return calculate_period(
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(20)),
                period_id=PeriodId(2026, 3),
                payment_date=date(2026, 3, 27),
                ccnl_id="edilizia-ance",
                level_code="2",
                opening_state=PeriodState.zero(),
                events=(_overtime(before),),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

    within, past = run(Decimal(0)), run(Decimal(245))
    (notice,) = (i for i in past.issues if i.code == OVERTIME_LIMIT_PASSED)
    assert not notice.blocks
    assert notice.status is CalculationStatus.FINAL
    assert "255 hours in the year" in notice.message
    assert within.period_gross == past.period_gross
    assert not any(i.code == OVERTIME_LIMIT_PASSED for i in within.issues)


_YEARLY = AnnualLimits(
    elastic_hours=Decimal(60),
    supplementary_hours=Decimal(40),
    provenance=_ance().provenance,
)


def _part_time(before: str | None, kind: OvertimeKind) -> OvertimeEvent:
    hours = None if before is None else Decimal(before)
    return OvertimeEvent(
        _DAY, hours=Decimal(10), kind=kind, yearly_overtime_hours_before=hours
    )


@pytest.mark.parametrize(
    ("kind", "last", "code", "word"),
    [
        (OvertimeKind.SUPPLEMENTARY, 30, SUPPLEMENTARY_LIMIT_PASSED, "supplementary"),
        (
            OvertimeKind.SUPPLEMENTARY_NIGHT,
            30,
            SUPPLEMENTARY_LIMIT_PASSED,
            "supplementary",
        ),
        (OvertimeKind.ELASTIC_INCREASE, 50, ELASTIC_LIMIT_PASSED, "elastic"),
        (
            OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE,
            50,
            ELASTIC_LIMIT_PASSED,
            "elastic",
        ),
    ],
)
def test_a_limit_in_hours_is_passed_by_the_hour_after_it(
    kind: OvertimeKind, last: int, code: str, word: str
) -> None:
    """No notice up to the limit, one past it, none without the hours before."""
    assert _codes(_part_time(str(last), kind), _YEARLY) == []
    assert _codes(_part_time(None, kind), _YEARLY) == []
    (notice,) = limit_notices(_part_time(str(last + 1), kind), _YEARLY)
    assert (notice.code, notice.blocks) == (code, False)
    assert notice.message == (
        f"{word} hours on 2026-03-10: {last + 11} in the year, past the CCNL "
        f"limit of {last + 10}; paid as worked"
    )


@pytest.mark.parametrize(
    "kind",
    [OvertimeKind.ELASTIC_PLACEMENT, OvertimeKind.ELASTIC_PLACEMENT_SHORT_NOTICE],
)
def test_the_hours_moved_have_no_limit(kind: OvertimeKind) -> None:
    """The clause limits the hours added, not those moved."""
    assert _codes(_part_time("1000", kind), _YEARLY) == []


def test_no_limit_on_the_supplementary_hours_without_a_clause() -> None:
    """Edilizia limits the elastic hours, not the supplementary ones."""
    assert _codes(_part_time("1000", OvertimeKind.SUPPLEMENTARY), _ance()) == []


def _autoscuole() -> AnnualLimits:
    rules = load_ccnl("autoscuole-unasca").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    limits = rules.time_supplements.annual_limits
    assert limits is not None
    return limits


def _supplementary(
    before: Decimal | None, annual: Decimal | None = Decimal(1000)
) -> OvertimeEvent:
    return OvertimeEvent(
        _DAY,
        hours=Decimal(10),
        kind=OvertimeKind.SUPPLEMENTARY,
        yearly_overtime_hours_before=before,
        agreed_annual_hours=annual,
    )


@pytest.mark.parametrize(
    ("event", "codes"),
    [
        (_supplementary(Decimal(290)), []),
        (_supplementary(Decimal(291)), [SUPPLEMENTARY_LIMIT_PASSED]),
        (_supplementary(None), []),
        (_supplementary(Decimal(900), None), []),
    ],
    ids=["within", "past", "count-unknown", "agreed-unknown"],
)
def test_supplementary_hours_past_30_percent(
    event: OvertimeEvent, codes: list[str]
) -> None:
    """Autoscuole art. 42 c. 17: 300 of 1000 agreed hours."""
    assert _codes(event, _autoscuole()) == codes


def test_the_messages_of_the_yearly_shares() -> None:
    """Each names the hours, the limit and the share."""
    (extra,) = limit_notices(_supplementary(Decimal(291)), _autoscuole())
    (elastic,) = limit_notices(_elastic(Decimal(303)), _ance())
    assert extra.message == (
        "supplementary hours on 2026-03-10: 301 in the year, past 300.00 (0.30 of "
        "the agreed annual hours); paid as worked"
    )
    assert elastic.message == (
        "elastic hours on 2026-03-10: 313 in the year, past 312.00 (0.30 of the "
        "agreed annual hours); paid as worked"
    )


def test_the_elastic_share_of_a_vertical_part_time() -> None:
    """Autoscuole art. 42 c. 23 limits a vertical or mixed part time alone."""
    event = _elastic(Decimal(199), Decimal(1000))
    limits = _autoscuole()
    (notice,) = limit_notices(event, limits, patterned=True)
    assert notice.code == ELASTIC_LIMIT_PASSED
    assert limit_notices(event, limits) == ()
