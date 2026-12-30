"""Selected signed renewal clauses, PDF pp. 10, 12, 17 and 19."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
_ID = "gomma-plastica-federazione-gomma-plastica"


def test_extra_child_illness_day_is_unpaid() -> None:
    """Art. 34 B c. 5-ter: an employer-approved eighth-hour day costs EUR 91.87.

    At F in January 2026 the pay is EUR 2,021.12 / 176 hours x 8.
    The employer establishes the child's age, illness and alternative parent.
    """
    result = regular_period(
        ccnl_id=_ID,
        level_code="F",
        events=(AbsenceEvent(date(2026, 1, 7), Decimal(8), no_pay_due=True),),
    )
    (absence,) = (d for d in result.decisions if d.capability == "absence")
    assert absence.amount == -Decimal("91.87")


def test_health_contribution_continues_during_approved_leave() -> None:
    """Title I E: an enrolled worker retains EUR 14 despite an unpaid day.

    The employer establishes enrolment, approval and the first four quarters.
    The retained share costs 14.00 + 14.00 x 10% = 15.40.
    """
    result = regular_period(
        ccnl_id=_ID,
        level_code="F",
        events=(AbsenceEvent(date(2026, 1, 7), Decimal(8), no_pay_due=True),),
    )
    assert [
        (item.item_id, item.amount)
        for item in result.pay_items
        if "fasg_p" in item.item_id
    ] == [
        ("fasg_p_2026-01-regular_er", Decimal("14.00")),
        ("fasg_p_2026-01-regular_solidarity", Decimal("1.40")),
    ]


def test_new_pension_employer_rates() -> None:
    """Title III: EUR 2,268.53 x 1.78% is EUR 40.38 in 2027.

    On the 2026 base, the 2028 rate of 2% would be EUR 44.08; tax tables for
    that year are not supplied, so only the fund schedule is checked.
    """
    result = member_run(
        _ID,
        "D",
        ("FONDOGOMMAPLASTICA", "0.0156"),
        5,
        date(2026, 3, 10),
        year=2027,
    )
    assert posted(result) == shares("40.38", "35.38", "4.04")
    (fund,) = load_ccnl(_ID).parameters.employer_funds
    assert fund.rate.value_at(date(2028, 1, 1)) == Decimal("0.02")
    assert (Decimal("2204.08") * fund.rate.value_at(date(2028, 1, 1))).quantize(
        Decimal("0.01")
    ) == Decimal("44.08")


def test_apprentice_initial_classification_floor() -> None:
    """Art. 2 A: D destination at two levels below pays F EUR 2,021.12.

    The employer states the destination and the contractual two-level step.
    """
    result = run(
        "regular",
        1,
        ccnl=_ID,
        hired=date(2025, 7, 1),
        employment={
            "level_code": "D",
            "contract_type": Apprentice(
                months_elapsed=6, track="professionalizzante", levels_below=2
            ),
        },
    )
    assert result.period_gross == Decimal("2021.12")
