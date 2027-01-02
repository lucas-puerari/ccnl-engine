"""Joint AIOP-ARIS CCNL of 8 October 2020, Art. 34(3-4), pp. 47-48."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")
_CCNL = "sanita-privata-aiop-aris"
_DAY = date(2026, 3, 10)
_PREVIOUS = InpsSicknessBase(Decimal(1000), Decimal(0))


def test_two_half_daily_parental_absences() -> None:
    """P. 47: half of six hours twice; one indemnified day after enhanced months."""
    leave = HourlyParentalLeaveEvent(
        hours=(
            LeaveHours(date(2026, 3, 10), Decimal(3)),
            LeaveHours(date(2026, 3, 11), Decimal(3)),
        ),
        child_born_on=date(2025, 6, 1),
        taken=ParentalLeaveTaken(90, 0, 0),
        average_daily_hours=Decimal(6),
        parental_base_pay=InpsSicknessBase(Decimal("1506.44"), Decimal(0)),
    )
    result = commercio_run(leave, ccnl_id=_CCNL, level_code="A1")
    # 6 x 1,506.44 / 156 off salary; INPS: 30% x (1,506.44 x 13/12) / 30.
    assert [i.amount for i in result.pay_items if i.kind == "absence_deduction"] == [
        Decimal("57.94")
    ]
    assert [i.amount for i in result.pay_items if i.kind == "maternity_item"] == [
        Decimal("16.32")
    ]


def test_disability_permits_keep_ferie_and_the_thirteenth_accrual() -> None:
    """P. 48: 'Tali permessi sono utili'; three days retain the March accruals."""
    event = DisabilityPermitEvent(days=tuple(date(2026, 3, n) for n in (10, 11, 12)))
    without = commercio_run(ccnl_id=_CCNL, level_code="A1")
    paid = commercio_run(event, ccnl_id=_CCNL, level_code="A1")
    # 1,506.44 / 26 x 3 is replaced by the disability permit benefit.
    assert [i.amount for i in paid.pay_items if i.kind == "maternity_item"] == [
        Decimal("173.82")
    ]
    assert [b.accrued for b in paid.leave_balances] == [
        b.accrued for b in without.leave_balances
    ]
    assert [x.months for x in paid.extra_months] == [
        x.months for x in without.extra_months
    ]


def test_compulsory_maternity_has_an_eighty_percent_current_pay_floor() -> None:
    """P. 46: 80% of 57.94 = 46.35; INPS 80% of 1,000 x 13/360 = 28.89."""
    leave = MaternityLeaveEvent(_DAY, _DAY, maternity_base_pay=_PREVIOUS)
    result = commercio_run(
        leave,
        ccnl_id=_CCNL,
        level_code="A1",
        category=WorkerCategory.IMPIEGATO,
        full_time_week_days=6,
    )
    (decision,) = (d for d in result.decisions if d.capability == "maternity_leave")
    assert decision.inputs["indemnity"] == Decimal("28.89")
    assert decision.inputs["integration"] == Decimal("17.46")
    assert decision.amount == Decimal("46.35")


@pytest.mark.parametrize(
    ("taken", "expected_inps", "top_up"),
    [
        ((90, 0, 0), "10.83", "4.23"),
        ((0, 0, 0), "28.89", "0.00"),
        ((90, 0, 90), "0.00", "15.06"),
    ],
    ids=["standard", "enhanced", "approved-unindemnified"],
)
def test_parental_leave_preserves_the_greater_of_contract_and_insurer(
    taken: tuple[int, int, int], expected_inps: str, top_up: str
) -> None:
    """P. 46: 30% x 1,506.44/30 = 15.06, against 10.83, 28.89 or zero INPS."""
    leave = ParentalLeaveEvent(
        _DAY,
        _DAY,
        date(2025, 9, 1),
        ParentalLeaveTaken(*taken),
        protection_ended_on=date(2025, 12, 1),
        parental_base_pay=_PREVIOUS,
        individual_income=Decimal(70000),
        prolonged=False,
    )
    result = commercio_run(
        leave,
        ccnl_id=_CCNL,
        level_code="A1",
        category=WorkerCategory.IMPIEGATO,
        full_time_week_days=6,
    )
    (decision,) = (d for d in result.decisions if d.capability == "parental_leave")
    assert decision.inputs["indemnity"] == Decimal(expected_inps)
    assert decision.inputs["integration"] == Decimal(top_up)
    assert "parental_top_up_history_unknown" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("prior", "indemnity", "top_up"),
    [("1000", "36.11", "10.24"), ("1506.44", "54.40", "0.00")],
    ids=["with-top-up", "inps-higher"],
)
def test_violence_leave_uses_maternity_floor_not_a_cut_and_keeps_accruals(
    prior: str, indemnity: str, top_up: str
) -> None:
    """P. 48: the 90th day receives at least 46.35, or more from INPS."""
    leave = GenderViolenceLeaveEvent(
        days=(_DAY,),
        days_taken_before=Decimal(89),
        violence_base_pay=InpsSicknessBase(Decimal(prior), Decimal(0)),
    )
    plain = commercio_run(
        ccnl_id=_CCNL,
        level_code="A1",
        category=WorkerCategory.IMPIEGATO,
        full_time_week_days=6,
    )
    paid = commercio_run(
        leave,
        ccnl_id=_CCNL,
        level_code="A1",
        category=WorkerCategory.IMPIEGATO,
        full_time_week_days=6,
    )
    (decision,) = (d for d in paid.decisions if d.capability == "gender_violence_leave")
    (tfr,) = (d for d in paid.decisions if d.capability == "tfr")
    assert decision.inputs["indemnity"] == Decimal(indemnity)
    assert decision.inputs["integration"] == Decimal(top_up)
    assert paid.leave_balances == plain.leave_balances
    assert paid.extra_months == plain.extra_months
    assert tfr.inputs["base"] == Decimal("1506.44")
