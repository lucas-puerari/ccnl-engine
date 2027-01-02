"""The service as an operaio the ferie count in part."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.models import LeaveEntitlementTier, LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.permit.supplements.models import PermitExtraHours
from italian_payroll_engine.leave.qualification.rules import (
    OPERAIO_SERVICE,
    ferie_months,
    operaio_service_notice,
    rotation_notice,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


@pytest.mark.parametrize(
    ("threshold", "weekly", "qualifies", "applies", "warns"),
    [
        (None, 15, None, False, False),
        (15, None, None, False, False),
        (15, 14, None, False, False),
        (15, 15, None, True, True),
        (15, 16, False, False, False),
        (15, 16, True, True, False),
    ],
)
def test_rotation_assumption_requires_the_count_and_is_nonblocking(
    threshold: int | None,
    weekly: int | None,
    applies: bool,
    *,
    qualifies: bool | None,
    warns: bool,
) -> None:
    """Only an opt-in and an unstated qualifying rotation use the threshold."""
    source = RuleProvenance(status=ProvenanceStatus.MISSING)
    extra = PermitExtraHours(
        hours=Decimal(8),
        qualifying_shifts=True,
        assume_qualifying_at_weekly_shifts=threshold,
        provenance=source,
    )
    permit = PermitRules(
        bucket=LeaveBucket.ROL,
        annual_hours=(PermitHours(hours=Decimal(72)),),
        extra_hours=(extra,),
        provenance=source,
    )
    rules = _rules(None).model_copy(update={"permits": (permit,)})
    facts = replace(_facts(0), qualifying_shifts=qualifies, weekly_shifts=weekly)
    assert extra.applies(facts.last_day, None, qualifies, weekly) is applies
    issues = rotation_notice(rules, facts)
    assert bool(issues) is warns
    if issues:
        (notice,) = issues
        assert (notice.status, notice.blocks) == (CalculationStatus.PROVISIONAL, False)
        assert "Employment.qualifying_shifts" in notice.message


def _rotation(extras: tuple[PermitExtraHours, ...]) -> LeaveRules:
    permit = PermitRules(
        bucket=LeaveBucket.ROL,
        annual_hours=(PermitHours(hours=Decimal(72)),),
        extra_hours=extras,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    return _rules(None).model_copy(update={"permits": (permit,)})


_CLAUSE = SourceLocation(
    source_document=SourceDocument(document_id="t", title="T", kind=SourceKind.ALTRO),
    section="Art. 26 c. 9",
)
_ROTATION = PermitExtraHours(
    hours=Decimal(8),
    qualifying_shifts=True,
    assume_qualifying_at_weekly_shifts=15,
    provenance=RuleProvenance(status=ProvenanceStatus.DERIVED, location=_CLAUSE),
)


def test_the_rotation_notice_says_what_to_state_and_where_it_comes_from() -> None:
    """A supplement without the assumption does not hide the next one."""
    plain = _ROTATION.model_copy(update={"assume_qualifying_at_weekly_shifts": None})
    facts = replace(_facts(0), weekly_shifts=15)

    (notice,) = rotation_notice(_rotation((plain, _ROTATION)), facts)

    assert notice == CalculationIssue(
        code="leave_qualifying_rotation_assumed",
        message=(
            "shift permits provisionally count the stated rotation as qualifying; "
            "state Employment.qualifying_shifts to confirm whether its shifts "
            "include the required night or weekend work"
        ),
        status=CalculationStatus.PROVISIONAL,
        source=_CLAUSE,
        capability="leave",
        cause=IssueCause.CONDITION,
        blocks=False,
    )


@pytest.mark.parametrize(
    ("limit", "held", "other"),
    [
        ({"subsectors": ("crm",)}, {"subsector": "crm"}, {"subsector": "tlc"}),
        (
            {"role": "shift"},
            {"roles": frozenset({"shift"})},
            {"roles": frozenset({"day"})},
        ),
        (
            {"role": "shift", "hired_by": date(2020, 1, 1)},
            {"roles": frozenset({"shift"}), "hired_on": date(2019, 1, 1)},
            {"roles": frozenset({"shift"}), "hired_on": date(2021, 1, 1)},
        ),
        ({"valid_from": date(2026, 9, 30)}, {}, {"month": 8}),
    ],
)
def test_the_rotation_notice_is_for_the_workers_of_the_supplement(
    limit: dict[str, object], held: dict[str, Any], other: dict[str, Any]
) -> None:
    """Sector, role, hire date and start of the clause."""
    rules = _rotation((_ROTATION.model_copy(update=limit),))
    facts = replace(_facts(0), weekly_shifts=15)

    assert len(rotation_notice(rules, replace(facts, **held))) == 1
    assert rotation_notice(rules, replace(facts, **other)) == ()


def _rules(share: str | None, *, accrues: bool = True) -> LeaveRules:
    accrual = FerieAccrual(
        operaio_service_share=None if share is None else Decimal(share)
    )
    return LeaveRules(
        default_annual_days=Decimal(20),
        entitlement_tiers=(
            LeaveEntitlementTier(service_months_min=0, annual_days=Decimal(20)),
            LeaveEntitlementTier(service_months_min=132, annual_days=Decimal(25)),
        ),
        ferie_accrual=accrual if accrues else None,
    )


def _facts(months: int | None, as_operaio: int | None = None) -> AccrualFacts:
    return AccrualFacts(
        year=2026,
        month=9,
        service=MonthService(30, 30),
        headcount=60,
        seniority_months=months,
        operaio_months=as_operaio,
    )


@pytest.mark.parametrize(
    ("share", "months", "as_operaio", "counted"),
    [
        ("0.5", 180, 96, 132),
        ("0.5", 180, 97, 131),
        ("0.25", 100, 40, 70),
        ("0", 100, 40, 60),
        ("0.5", 180, None, 180),
        (None, 180, 96, 180),
        ("0.5", None, 96, None),
    ],
)
def test_the_months_the_ferie_count(
    share: str | None, months: int | None, as_operaio: int | None, counted: int | None
) -> None:
    """The months as an operaio at their share, a part of a month left out."""
    assert ferie_months(_rules(share), _facts(months, as_operaio)) == counted


def test_ferie_without_an_accrual_count_the_whole_service() -> None:
    """A CCNL whose ferie do not accrue has no clause."""
    assert ferie_months(_rules("0.5", accrues=False), _facts(180, 96)) == 180


@pytest.mark.parametrize(
    ("share", "months", "as_operaio"),
    [
        ("0.5", None, None),
        ("0.5", 180, 0),
        ("0.5", 131, None),
        ("0.5", 264, None),
        (None, 180, None),
    ],
)
def test_no_notice_where_the_fact_changes_nothing(
    share: str | None, months: int | None, as_operaio: int | None
) -> None:
    """Stated, out of reach or without the clause."""
    assert operaio_service_notice(_rules(share), _facts(months, as_operaio)) == ()


def test_the_notice_names_the_days_and_the_input() -> None:
    """The run can be paid as it is."""
    (notice,) = operaio_service_notice(_rules("0.5"), _facts(180))

    assert notice.code == OPERAIO_SERVICE
    assert (notice.status, notice.blocks) == (CalculationStatus.FINAL, False)
    assert (notice.capability, notice.cause) == ("leave", IssueCause.CONDITION)
    assert "at 25 days a year" in notice.message
    assert "down to 20 days: state SeniorityFact.operaio_months" in notice.message


@pytest.mark.parametrize("months", [-1, True])
def test_the_months_are_a_whole_number_from_zero(months: int) -> None:
    """The error names the field."""
    with pytest.raises(InvalidInputError, match=r"SeniorityFact\.operaio_months"):
        SeniorityFact(
            180,
            _facts(1).last_day,
            SenioritySource.PAYSLIP,
            operaio_months=months,
        )


def test_a_role_with_days_of_its_own_needs_no_notice() -> None:
    """30 days for the role whatever the service: the fact changes nothing."""
    rules = _rules("0.5")
    of_role = LeaveEntitlementTier(
        service_months_min=0, annual_days=Decimal(30), role="shift"
    )
    rules = rules.model_copy(
        update={"entitlement_tiers": (*rules.entitlement_tiers, of_role)}
    )
    facts = replace(_facts(180), roles=frozenset({"shift"}))

    assert operaio_service_notice(rules, facts) == ()
