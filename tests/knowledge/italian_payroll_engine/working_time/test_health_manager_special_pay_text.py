"""Hours, activities and refunds of the Area Sanità, March 2026.

Both agreements with five to fifteen years of service. The doctor has
3,846.60 + 728.15 + 38.47 + 993.33 = 5,606.55 a month, the health manager
3,846.60 + 124.19 + 38.47 + 565.09 = 4,574.35.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.absence.inputs import DISCIPLINARY_SUSPENSION
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    DocumentedRefund,
    OvertimeEvent,
    OvertimeKind,
    SeparateWorkEvent,
    SeparateWorkKind,
    TravelAllowanceEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as metal_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_DAY = date(2026, 3, 2)
_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"
_HEALTH = "dirigenza-sanitaria-area-sanita-aran"
pytestmark = pytest.mark.census(
    "dirigenza-sanitaria-medico-veterinaria-aran",
    "dirigenza-sanitaria-area-sanita-aran",
)
_BOTH = pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])


def _run(agreement: str, *events: WorkEvent, **facts: Any) -> PeriodResult:  # noqa: ANN401
    facts = {"hired": date(2018, 1, 1), "roles": frozenset(), **facts}
    return metal_run(
        3,
        *events,
        ccnl=agreement,
        level="DIRIGENTE",
        category=WorkerCategory.DIRIGENTE,
        **facts,
    )


@pytest.mark.parametrize(
    ("agreement", "before", "variable", "role", "amount"),
    [
        (_MEDICAL, 0, 0, None, "134.32"),
        (_MEDICAL, 19, 0, None, "142.11"),
        (_MEDICAL, 0, 500, None, "146.30"),
        (_MEDICAL, 0, 0, "specialista_radiologico", "136.61"),
        (_HEALTH, 0, 0, None, "109.59"),
        (_HEALTH, 19, 0, None, "115.95"),
    ],
    ids=[
        "medical-within",
        "medical-crossing",
        "medical-variable-position",
        "medical-radiology",
        "health-within",
        "health-crossing",
    ],
)
def test_supplementary_hours_of_a_reduced_schedule(
    agreement: str, before: int, variable: int, role: str | None, amount: str
) -> None:
    """Art. 87(5)-(6), PDF p. 126, on the hour of Art. 59(2)(d), p. 96.

    The hour is the month with a twelfth of the thirteenth over 156: 5,606.55 x
    13/12 / 156 = 38.9344 and 4,574.35 x 13/12 / 156 = 31.7663. Three hours at
    115% are 134.32 and 109.59. Of 80 agreed monthly hours the quarter is 20:
    after 19, one hour at 115% and two at 125% are 142.11 and 115.95. A variable
    position of 500 makes the hour 42.4066; the radiology allowance, paid
    twelve times, adds 103.29 / 156 and makes it 39.5965.
    """
    event = OvertimeEvent(
        _DAY,
        Decimal(3),
        kind=OvertimeKind.SUPPLEMENTARY,
        supplementary_hours_before=Decimal(before),
        agreed_monthly_hours=Decimal(80),
    )
    elements = (
        (IndividualElement("posizione_variabile", Decimal(variable)),)
        if variable
        else ()
    )
    result = _run(
        agreement,
        event,
        week=(19, 38),
        elements=elements,
        roles=frozenset({role} if role else ()),
    )

    assert paid(result, "_evt0") == Decimal(amount)


@_BOTH
def test_the_same_supplementary_rates_since_2019(agreement: str) -> None:
    """2016-2018 Art. 112(5)-(6), PDF p. 139: 15% and, past the quota, 25%."""
    rules = load_ccnl(agreement).work_rules
    assert rules is not None
    hours = rules.time_supplements
    assert hours is not None
    assert hours.supplementary_excess is not None
    (band,) = (b for b in hours.overtime_bands if b.code == "OT_SUPPLEMENTARE")
    day = date(2020, 3, 1)
    assert band.rate.value_at(day) == Decimal("0.15")
    assert hours.supplementary_excess.rate.value_at(day) == Decimal("0.25")


@_BOTH
@pytest.mark.parametrize(
    ("activity", "amount"),
    [
        (SeparateWorkKind.TEACHING_OUTSIDE_HOURS, "77.46"),
        (SeparateWorkKind.TEACHING_INSIDE_HOURS, "18.00"),
    ],
    ids=["outside-hours", "inside-hours"],
)
def test_three_hours_of_teaching(
    agreement: str, activity: SeparateWorkKind, amount: str
) -> None:
    """Art. 45(9), PDF p. 75: 3 x 25.82 outside the schedule, 3 x 6 inside."""
    result = _run(agreement, SeparateWorkEvent(_DAY, Decimal(3), activity))

    assert paid(result, f"_evt0_{activity}") == Decimal(amount)


@_BOTH
@pytest.mark.parametrize(
    ("hours", "receipts", "amount"),
    [
        ("7.5", "30", "0"),
        ("8", "30", "22.26"),
        ("12", "18", "18"),
        ("13", "60", "44.26"),
    ],
    ids=["too-short", "one-meal-cap", "actual-cost", "two-meal-cap"],
)
def test_meals_of_a_mission(
    agreement: str, hours: str, receipts: str, amount: str
) -> None:
    """2016-2018 Art. 80(1)(c)-(d), PDF p. 100: documented cost up to the cap."""
    event = TravelAllowanceEvent(
        _DAY,
        1,
        True,
        "one",
        mission_hours=Decimal(hours),
        distance_km=Decimal(60),
        eligible_meal_expenses=Decimal(receipts),
    )

    assert paid(_run(agreement, event), "_evt0") == Decimal(amount)


@_BOTH
def test_special_missions_and_transport_refunds(agreement: str) -> None:
    """Two special days at 25.82 are 51.64; 42 of transport receipts stay 42.

    2016-2018 Art. 80(2), PDF p. 100; 2019-2021 Art. 58(2), p. 94.
    """
    special = TravelAllowanceEvent(_DAY, 2, True, "none", special_mission=True)
    receipts = TravelAllowanceEvent(
        _DAY,
        1,
        True,
        "none",
        documented_refund=DocumentedRefund(
            "offsite_transport", Decimal(42), Decimal(42)
        ),
    )

    assert paid(_run(agreement, special), "_evt0") == Decimal("51.64")
    assert paid(_run(agreement, receipts), "_evt0") == Decimal(42)


@_BOTH
@pytest.mark.parametrize(
    ("local", "amount"),
    [(1000, "6800"), (2500, "7500")],
    ids=["national-floor", "higher-local-award"],
)
def test_the_uplift_of_the_highest_rated(
    agreement: str, local: int, amount: str
) -> None:
    """Art. 70(6)-(7), PDF pp. 106-107: at least 30% of the mean award.

    An award of 5,000 with a mean of 6,000: 5,000 + 1,800, or + 2,500 when the
    local agreement gives more.
    """
    award = BonusEvent(
        date(2026, 3, 10),
        Decimal(5000),
        positive_rating_mean=Decimal(6000),
        local_rating_premium=Decimal(local),
    )

    assert paid(_run(agreement, award), "_evt0") == Decimal(amount)


def _suspended(first: int, last: int, days: int, *, paid_days: bool) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 3, first),
        Decimal(days) * Decimal("7.6"),
        end_date=date(2026, 3, last),
        working_days=days,
        reason="paid_precautionary_suspension"
        if paid_days
        else DISCIPLINARY_SUSPENSION,
        no_pay_due=not paid_days,
    )


@pytest.mark.parametrize(
    ("agreement", "month", "three_days"),
    [(_MEDICAL, "5606.55", "646.91"), (_HEALTH, "4574.35", "527.81")],
    ids=["medical", "health"],
)
def test_the_suspension_during_the_disciplinary_proceedings(
    agreement: str, month: str, three_days: str
) -> None:
    """Art. 50(1)-(2), PDF p. 85; Arts. 49(5)-(8) and 59(3), pp. 81 and 96.

    The whole of March suspended keeps the whole pay, more than thirty days
    included. A final sanction of three days takes off 3/26: 5,606.55 x 3 / 26 =
    646.91 and 4,574.35 x 3 / 26 = 527.81.
    """
    pending = _run(agreement, _suspended(1, 31, 22, paid_days=True))
    final = _run(
        agreement,
        _suspended(2, 4, 3, paid_days=False),
        _suspended(5, 6, 2, paid_days=True),
    )

    assert pending.unpaid_absence_deduction == 0
    assert gross_before_public_tfr(pending, paid=True) == Decimal(month)
    assert final.unpaid_absence_deduction == Decimal(three_days)
