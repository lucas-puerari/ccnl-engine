"""Approved paid time in the joint AIOP-ARIS CCNL of 8 October 2020."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, BonusEvent
from italian_payroll_engine.inputs import Apprentice, WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNL = "sanita-privata-aiop-aris"
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def _unchanged(leave: PeriodResult, normal: PeriodResult, gross: str) -> None:
    """Check that approved time substitutes for work without changing wages."""
    assert leave.paid_gross == normal.paid_gross == Decimal(gross)
    assert leave.period_net == normal.period_net
    assert leave.leave_balances == normal.leave_balances
    assert leave.extra_months == normal.extra_months
    for capability in ("tfr", "inps_employee", "inps_employer", "irpef"):
        left = [d.amount for d in leave.decisions if d.capability == capability]
        right = [d.amount for d in normal.decisions if d.capability == capability]
        assert left
        assert left == right


@pytest.mark.parametrize(
    ("reason", "hours", "end", "roles"),
    [
        ("bereavement", 24, 14, ()),
        ("marriage_leave", 72, 24, ()),
        ("fitness_exam", 2, 10, ()),
        ("personal_family_leave", 6, 10, ()),
        ("radiology_leave", 72, 24, ("radiation_risk",)),
        ("residence_permit", 4, 10, ()),
        ("safety_representative_leave", 6, 10, ("safety_representative",)),
        ("study_exam", 6, 10, ()),
        ("union_assembly", 5, 10, ()),
        ("union_leader_leave", 12, 11, ("union_leader",)),
        ("safety_representative_training", 6, 10, ("safety_representative",)),
    ],
    ids=[
        "bereavement",
        "marriage",
        "fitness",
        "personal",
        "radiology",
        "residence",
        "safety-duties",
        "exams",
        "assembly",
        "union-office",
        "safety-training",
    ],
)
def test_approved_permission_is_paid_without_spending_ferie(
    reason: str, hours: int, end: int, roles: tuple[str, ...]
) -> None:
    """March A1: none of the missed hours deduct 1,506.44/156.

    Radiology also retains the 103.29 monthly allowance. For bereavement
    the 9th was worked: pay the approved spell starting on the 10th.
    """
    event = AbsenceEvent(
        date(2026, 3, 10),
        Decimal(hours),
        end_date=date(2026, 3, end),
        reason=reason,
        no_pay_due=False,
        suspends_accrual=False,
    )
    held = frozenset(roles)
    leave = commercio_run(event, ccnl_id=_CCNL, level_code="A1", roles=held)
    normal = commercio_run(ccnl_id=_CCNL, level_code="A1", roles=held)
    _unchanged(leave, normal, "1609.73" if reason == "radiology_leave" else "1506.44")


def test_approved_cup_visit_is_paid_at_half_time() -> None:
    """Art. 34(8), p. 49: three of the six eligible yearly hours cost no wages."""
    event = AbsenceEvent(
        date(2026, 3, 10),
        Decimal(3),
        reason="cup_medical_visit",
        no_pay_due=False,
        suspends_accrual=False,
    )
    half, full = WeeklyHours(Decimal(18)), WeeklyHours(Decimal(36))
    leave = commercio_run(
        event,
        ccnl_id=_CCNL,
        level_code="A1",
        weekly_hours=half,
        full_time_weekly_hours=full,
    )
    normal = commercio_run(
        ccnl_id=_CCNL, level_code="A1", weekly_hours=half, full_time_weekly_hours=full
    )
    _unchanged(leave, normal, "753.22")


def test_radiology_permission_is_limited_to_fifteen_calendar_days() -> None:
    """Art. 61(a), p. 90: a sixteenth day is not part of this continuous permit."""
    event = AbsenceEvent(
        date(2026, 3, 10),
        Decimal(72),
        end_date=date(2026, 3, 25),
        reason="radiology_leave",
        no_pay_due=False,
        suspends_accrual=False,
    )
    with pytest.raises(InvalidInputError, match=r"covers 15 day\(s\), not the 16"):
        commercio_run(
            event, ccnl_id=_CCNL, level_code="A1", roles=frozenset({"radiation_risk"})
        )


def test_an_apprentice_is_paid_for_approved_training_inside_the_shift() -> None:
    """Art. 23, p. 30: six external course hours cost none of 1,467.45 x 85%."""
    event = AbsenceEvent(
        date(2026, 3, 10),
        Decimal(6),
        reason="apprentice_training",
        no_pay_due=False,
        suspends_accrual=False,
    )
    contract = Apprentice(
        months_elapsed=2,
        track="Apprendistato professionalizzante 18 mesi",
        hired_on_unemployment_benefit=False,
    )
    leave = commercio_run(event, ccnl_id=_CCNL, level_code="A", contract_type=contract)
    normal = commercio_run(ccnl_id=_CCNL, level_code="A", contract_type=contract)
    _unchanged(leave, normal, "1247.33")


def test_precautionary_suspension_retains_half_pay_and_family_award() -> None:
    """Art. 42 p. 58: five days of 1,953.87/26 lose half, or 187.87.

    This is not a disciplinary fine. The taxable wage is 1,766.00; an
    illustrative eligible family benefit of 20 does not join that base.
    """
    suspension = AbsenceEvent(
        date(2026, 3, 10),
        Decimal(30),
        end_date=date(2026, 3, 14),
        working_days=5,
        no_pay_due=False,
        suspends_accrual=False,
        reason="precautionary_suspension",
    )
    benefit = BonusEvent(date(2026, 3, 10), Decimal(20), kind="family_allowance")
    result = commercio_run(
        suspension, benefit, ccnl_id=_CCNL, level_code="D", full_time_week_days=6
    )
    assert result.unpaid_absence_deduction == Decimal("187.87")
    for capability in ("tfr", "inps_employee"):
        (decision,) = (d for d in result.decisions if d.capability == capability)
        assert decision.inputs["base"] == Decimal("1766.00")
    assert result.paid_gross == Decimal("1786.00")
