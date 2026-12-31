"""Fiavet signed 2019 arts. 128-129 and 131, pp. 51-53.

Fifteen calendar days of marriage/civil-union leave outside probation;
five days for a documented family emergency, or eight with distance;
150 study hours in three years, approved by the employer under art. 131.
March level 4: a fully paid absence maintains EUR 1640.69.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, StudyPermitEvent
from italian_payroll_engine.leave.study.models import StudyPermitKind
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


@pytest.mark.parametrize(
    ("reason", "end", "worked_days"),
    [
        ("marriage_leave", 16, 11),
        ("family_emergency_leave", 6, 5),
        ("family_emergency_travel_leave", 9, 6),
    ],
    ids=["marriage", "family", "family-distance"],
)
def test_approved_special_leave_keeps_the_monthly_minimum(
    reason: str, end: int, worked_days: int
) -> None:
    """The paid share leaves all EUR 1640.69; the engine prices the days."""
    leave = AbsenceEvent(
        date(2026, 3, 2),
        Decimal(8 * worked_days),
        end_date=date(2026, 3, end),
        working_days=worked_days,
        reason=reason,
    )
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        events=(leave,),
        employment={"roles": frozenset({"approved_marriage_leave"})},
    )
    assert result.period_gross == Decimal("1640.69")
    assert not any(i.kind == "absence_deduction" and i.amount for i in result.pay_items)


def test_an_unpaid_day_takes_a_twenty_sixth() -> None:
    """Art. 145 c. 2, p. 56: 1640.69 / 26 = 63.10 for one day, 189.31 for three."""
    withheld = [
        sum(
            item.amount
            for item in run(
                "regular",
                3,
                ccnl=_AGREEMENT,
                events=(
                    AbsenceEvent(
                        date(2026, 3, 2),
                        Decimal(8 * days),
                        end_date=date(2026, 3, 1 + days),
                        working_days=days,
                    ),
                ),
            ).pay_items
            if item.kind == "absence_deduction"
        )
        for days in (1, 3)
    ]

    assert withheld == [Decimal("63.10"), Decimal("189.31")]


def test_approved_study_hours_keep_pay_up_to_the_three_year_quota() -> None:
    """142 previously used + 8 now = 150; one further hour falls outside the cap."""
    day = date(2026, 3, 10)
    permit = StudyPermitEvent(
        day, StudyPermitKind.RIGHT_TO_STUDY, Decimal(8), Decimal(142)
    )
    excess = StudyPermitEvent(
        day, StudyPermitKind.RIGHT_TO_STUDY, Decimal(8), Decimal(143)
    )
    worker = {"roles": frozenset({"approved_study_permit"})}
    employer = {"headcount": Headcount(50)}
    paid = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        events=(permit,),
        employment=worker,
        employer=employer,
    )
    assert paid.period_gross == Decimal("1640.69")
    with pytest.raises(InvalidInputError, match="150"):
        run(
            "regular",
            3,
            ccnl=_AGREEMENT,
            events=(excess,),
            employment=worker,
            employer=employer,
        )
