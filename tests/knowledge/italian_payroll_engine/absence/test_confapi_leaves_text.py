"""Unionmeccanica-Confapi: marriage, medical permits, violence, recall, fines.

CCNL of 3 July 2017, art. 56 (p. 140), art. 59 (p. 143) and art. 74 (p. 167);
renewal of 26 May 2021, art. 65 bis (pp. 14-15); renewal of 4 June 2026, art.
55 bis (p. 29).  Level 5 with one scatto: 2,285.84 a month, 13.21295 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    DisciplinaryFineEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
    MilitaryRecallEvent,
)
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
)

pytestmark = pytest.mark.census("metalmeccanico-confapi")


@pytest.mark.parametrize(
    ("category", "allowance", "deducted"),
    [
        pytest.param(OPERAIO, "615.42", "679.95", id="operaio"),
        pytest.param(IMPIEGATO, "0", "0", id="impiegato"),
    ],
)
def test_the_marriage_leave(category: object, allowance: str, deducted: str) -> None:
    """INPS owes an operaio 2,285.84 x 7 / 26 = 615.42, / 0.9051 = 679.95.

    The net pay is that of a month worked, 1,845.87, for both.
    """
    days = tuple(date(2026, 9, day) for day in range(7, 22))
    event = DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE)
    result = run(9, event, category=category)  # type: ignore[arg-type]

    assert paid(result, "_inps") == Decimal(allowance)
    assert paid(result, "_abs") == Decimal(deducted)
    assert result.period_net == Decimal("1845.87")


@pytest.mark.parametrize(
    ("days", "top_up"),
    [
        pytest.param((date(2026, 9, 7), date(2026, 9, 8)), "52.52", id="after"),
        pytest.param((date(2026, 6, 3), date(2026, 6, 4)), "26.26", id="across"),
        pytest.param((date(2026, 6, 1), date(2026, 6, 3)), "0", id="before"),
    ],
)
def test_the_medical_permits_from_the_renewal(
    days: tuple[date, ...], top_up: str
) -> None:
    """Ten hours are 132.13: INPS 79.61, the employer 52.52 from 4 June 2026.

    The average day: 2,285.84 / 26 + 2,285.84 / 300 = 95.5362, 11.94 an hour,
    x 66.66% x 10 = 79.61.  Of five hours before the renewal and five after,
    half of the 52.52.
    """
    event = DisabilityPermitEvent(
        (),
        tuple(LeaveHours(day, Decimal(5)) for day in days),
        kind=InsuredPermitKind.MEDICAL,
        permit_base_pay=InpsSicknessBase(Decimal("2285.84"), Decimal(0), paid_days=26),
    )
    result = run(days[0].month, event)

    assert paid(result, "_abshours") == Decimal("132.13")
    assert paid(result, "_inpshours") == Decimal("79.61")
    assert paid(result, "_intg") == Decimal(top_up)


def test_the_fourth_month_of_the_leave_for_violence() -> None:
    """Ten working days after the ninety of INPS: 87.917 each, by the employer."""
    days = tuple(date(2026, 10, d) for d in (5, 6, 7, 8, 9, 10, 12, 13, 14, 15))
    event = GenderViolenceLeaveEvent(days=days, days_taken_before=Decimal(90))
    result = run(10, event)

    assert paid(result, "_abs") == paid(result, "_own") == Decimal("879.17")


def test_a_month_of_recall_to_arms() -> None:
    """Art. 59 refers to the law: the pay with its twelfth, x 13 / 12."""
    event = MilitaryRecallEvent(date(2026, 10, 1), date(2026, 10, 31))
    result = run(10, event)

    assert paid(result, "_abs") == Decimal("2285.84")
    assert paid(result, "_inps") == Decimal("2476.33")


@pytest.mark.parametrize(
    ("fine", "withheld"),
    [pytest.param("100", "38.95", id="cut"), pytest.param("30", "30", id="whole")],
)
def test_the_most_of_a_fine(fine: str, withheld: str) -> None:
    """Three hours of the minimo: 2,245.87 / 173 x 3 = 38.95."""
    event = DisciplinaryFineEvent(date(2026, 9, 10), Decimal(fine))

    lost = run(9).period_net - run(9, event).period_net
    assert lost == Decimal(withheld)
