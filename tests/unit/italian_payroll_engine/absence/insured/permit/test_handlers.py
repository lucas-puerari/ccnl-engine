"""Disability permits choose the statutory treatment of their reason and schedule."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.permit.handlers import (
    _handle_disability_permit,
)
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

D = Decimal
_DAY = date(2026, 3, 10)
_PORTIERI = "portieri-fabbricati-confedilizia"


def test_calendar_paid_worker_converts_a_whole_day_to_scheduled_hours() -> None:
    """Art. 43 replaces the actual eight scheduled hours and two stated hours."""
    event = DisabilityPermitEvent((_DAY,), (LeaveHours(date(2026, 3, 11), D(2)),))
    hired = date(2020, 1, 1)
    req = replace(
        _req(3, event, slug=_PORTIERI, level="B4", category=None),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(hired),
    )
    effect = _handle_disability_permit(event, event_context(req))
    # B4 minimum 1342.34 plus two steps of 13.84, divided by 173.
    amount = ((D("1342.34") + 2 * D("13.84")) / 173 * 10).quantize(D(".01"))
    (item,) = effect.items
    assert item.kind == "maternity_item"
    assert (item.item_id, item.amount, item.absence_days) == (
        "evt0_inpshours",
        amount,
        D(10),
    )
    assert not effect.issues


def test_without_a_daily_quota_a_day_cannot_be_replaced() -> None:
    """The missing CCNL quota blocks posting the permit at all."""
    effect = _handle_disability_permit(
        DisabilityPermitEvent((_DAY,)), event_context(_req(3), daily_quota=False)
    )
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "disability_permits",
        True,
    )


@pytest.mark.parametrize(
    ("day", "field"),
    [
        (date(2026, 3, 14), "DisabilityPermitEvent.days"),
        (date(2026, 3, 15), "DisabilityPermitEvent.days"),
        (date(2026, 4, 1), "DisabilityPermitEvent"),
    ],
)
def test_whole_permit_on_a_day_with_no_schedule_is_refused(
    day: date, field: str
) -> None:
    """A weekend with no scheduled hours or a day outside the run is refused."""
    event = DisabilityPermitEvent((day,))
    ctx = event_context(_req(3, event, slug=_PORTIERI, level="B4", category=None))
    with pytest.raises(InvalidInputError) as error:
        _handle_disability_permit(event, ctx)
    assert (error.value.field, error.value.feature) == (
        field,
        "disability_permits",
    )
    if field == "DisabilityPermitEvent.days":
        assert str(error.value) == (
            f"DisabilityPermitEvent.days: the worker has no hours on {day}; "
            "state the days of his week in Employment.full_time_week_days "
            "or work_pattern"
        )


def test_no_hourly_base_keeps_the_daily_permit_and_blocks_only_the_hour_price() -> None:
    """A sourced daily quota remains payable when the hourly rule is missing."""
    event = DisabilityPermitEvent((_DAY,), (LeaveHours(date(2026, 3, 11), D(4)),))
    ctx = replace(event_context(_req(3, event)), hourly=HourlyTerms())
    effect = _handle_disability_permit(event, ctx)
    quota = (D("2158.26") / 26).quantize(D(".01"))
    assert {i.kind: i.amount for i in effect.items} == {
        "absence_deduction": quota,
        "maternity_item": quota,
    }
    assert {i.item_id for i in effect.items} == {"evt0_abs", "evt0_inps"}
    (issue,) = effect.issues
    assert (issue.code, issue.blocks) == ("disability_permit_hours_underived", True)
    assert issue.capability == "disability_permits"
    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.INCOMPLETE,
        issue.code,
        quota,
    )


def test_monthly_worker_gets_an_insured_replacement_for_permit_hours() -> None:
    """Deduct the permit hours at the CCNL quota and advance them in full."""
    event = DisabilityPermitEvent((), (LeaveHours(_DAY, D(2)),))
    # The C3 monthly pay is divided by the CCNL hourly divisor of 173.
    amount = (D("2158.26") / 173 * 2).quantize(D(".01"))
    effect = _handle_disability_permit(event, event_context(_req(3, event)))
    assert [(i.item_id, i.amount) for i in effect.items] == [
        ("evt0_abshours", amount),
        ("evt0_inpshours", amount),
    ]
    assert effect.cover is DayCover.INSURER
    assert effect.issues == []
    (decision,) = effect.decisions
    assert decision.status is CalculationStatus.FINAL


@pytest.mark.parametrize(
    ("kind", "stated_base"),
    [
        (InsuredPermitKind.MEDICAL, True),
        (InsuredPermitKind.MEDICAL, False),
        (InsuredPermitKind.MARRIAGE, False),
    ],
)
def test_partial_allowance_does_not_use_full_disability_permit_rates(
    kind: InsuredPermitKind, stated_base: bool
) -> None:
    """Medical is at 66.66%; marriage advances only seven twenty-sixths."""
    if kind is InsuredPermitKind.MEDICAL:
        event = DisabilityPermitEvent(
            (),
            (LeaveHours(_DAY, D(2)),),
            kind=kind,
            permit_base_pay=(
                InpsSicknessBase(D(2600), D(0), paid_days=26) if stated_base else None
            ),
        )
        # Without prior earnings, use the run's pay and thirteenth over 30 days.
        daily = (
            D(2600) / 26 + D(2600) / 300
            if stated_base
            else D("2158.26") / 30 + D("2158.26") / 360
        )
        advance = (daily / 8 * 2 * D(".6666")).quantize(D(".01"))
        suffix = "inpshours"
    else:
        event = DisabilityPermitEvent(
            tuple(date(2026, 3, i) for i in range(10, 25)), kind=kind
        )
        advance = (D("2158.26") * 7 / 26).quantize(D(".01"))
        suffix = "inps"
    effect = _handle_disability_permit(event, event_context(_req(3, event)))
    assert [
        (i.item_id, i.amount) for i in effect.items if i.kind == "maternity_item"
    ] == [(f"evt0_{suffix}", advance)]
