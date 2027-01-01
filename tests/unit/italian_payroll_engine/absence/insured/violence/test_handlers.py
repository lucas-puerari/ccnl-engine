"""Cash settlement and payer of protected leave in a private-sector contract."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.violence.handlers import (
    _handle_gender_violence_leave,
)
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
)
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.absence.insured.public.builders import context

_FIRST = date(2026, 4, 7)
_NEXT = date(2026, 4, 8)
# Commercio IV: 1823.00 / 26, with each fixed element rounded separately.
_DAILY = Decimal("70.11")


def test_a_day_shared_with_inps_pays_the_employer_fraction() -> None:
    """An hourly half plus half the next day use the last statutory day."""
    ctx = context("commercio-confcommercio", "4", month=4)
    leave = GenderViolenceLeaveEvent(
        (_NEXT,),
        (LeaveHours(_FIRST, Decimal(2)),),
        violence_base_pay=InpsSicknessBase(Decimal(1800), Decimal(0)),
        days_taken_before=Decimal(89),
    )
    effect = _handle_gender_violence_leave(leave, ctx)
    # Art. 17: full current pay on the employer half, 70.11 / 2, rounded up.
    # INPS owes 1800 / 30 plus two ratei (1800 * 2 / 12 / 30), i.e. 70.00.
    hourly = Decimal("21.70")  # 1823.00 / 168 * 2.
    assert {item.item_id: item.amount for item in effect.items} == {
        "evt0_abs": _DAILY,
        "evt0_habs": hourly,
        "evt0_inps": Decimal(70),
        "evt0_own": Decimal("35.06"),
    }
    assert effect.cover is DayCover.INSURER
    assert not effect.issues
    (decision,) = effect.decisions
    assert decision.inputs["first_day"] == _FIRST.isoformat()
    assert decision.inputs["last_day"] == _NEXT.isoformat()
    assert decision.inputs["deduction"] == _DAILY + hourly
    assert decision.inputs["integration"] == Decimal("35.06")


def test_employer_hourly_extension_pays_only_minimum_and_drops_accrual() -> None:
    """Acconciatura art. 61 bis: 30% of tabellare only, no TFR for the extension."""
    ctx = context(
        "acconciatura-estetica-confartigianato", "3", WorkerCategory.OPERAIO, 8
    )
    leave = GenderViolenceLeaveEvent(
        hours=(LeaveHours(date(2026, 8, 3), Decimal(4)),),
        days_taken_before=Decimal(90),
    )
    effect = _handle_gender_violence_leave(leave, ctx)
    # 1495.25 / 173 * 4 deducted; 1472.00 / 173 * 4 * 30% paid.
    assert {item.item_id: item.amount for item in effect.items} == {
        "evt0_habs": Decimal("34.57"),
        "evt0_own": Decimal("10.21"),
    }
    assert effect.cover is DayCover.EMPLOYER
    assert not effect.issues
    (decision,) = effect.decisions
    assert decision.inputs["indemnity"] == 0
    assert decision.inputs["integration"] == Decimal("10.21")
    # The full absent hours leave the TFR base; the substitute pay stays out.
    assert effect.tfr_delta == -Decimal("34.57")


@pytest.mark.parametrize("hourly_known", [True, False])
def test_statutory_half_day_needs_both_pay_bases(*, hourly_known: bool) -> None:
    """Missing bases flag the fallback indemnity and, if needed, the unpriced hours."""
    ctx = context("commercio-confcommercio", "4", month=4)
    ctx = replace(ctx, insured=replace(present(ctx.insured), rules=None))
    if not hourly_known:
        ctx = replace(ctx, hourly=HourlyTerms())
    leave = GenderViolenceLeaveEvent(hours=(LeaveHours(_FIRST, Decimal(2)),))
    effect = _handle_gender_violence_leave(leave, ctx)
    cash = {item.item_id: item.amount for item in effect.items}
    # Fixed pay plus 2 ratei, over 30 days, for half a statutory day.
    assert cash.pop("evt0_inps") == Decimal("35.45")  # 1823 * 14 / 12 / 30 / 2
    assert cash == ({"evt0_habs": Decimal("21.70")} if hourly_known else {})
    expected = [("violence_base_pay_unknown", True)]
    if not hourly_known:
        expected.append(("gender_violence_hours_underived", True))
    assert [(issue.code, issue.blocks) for issue in effect.issues] == expected
    assert effect.cover is DayCover.INSURER


def test_missing_quota_prevents_any_settlement() -> None:
    """Without a daily quota, the handler posts nothing and blocks the result."""
    ctx = context("commercio-confcommercio", "4", month=4)
    effect = _handle_gender_violence_leave(
        GenderViolenceLeaveEvent((_FIRST,)),
        replace(ctx, insured=replace(present(ctx.insured), pay=None)),
    )
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "gender_violence_leave",
        True,
    )
