"""Edilizia ANCE impiegati: trasferta, transfer, courses and agreed amounts.

Coordinated text of 2025 (PDF 22363708bbe4):

- art. 56 (p. 47): the refund of the expenses and 15% of board and lodging with
  a night away, of the board alone for a whole day;
- art. 57 (p. 48): "mezza mensilità degli elementi di cui ai nn. 1, 2, 3, 4, 5
  dell'art. 44", a month with dependants, and "cinque giornate" for each
  member of the family who moves along; half exempt to 1,549.37 (art. 51 c. 7
  TUIR); the 140.00 of the quadri count for it (art. 76, p. 55);
- arts. 51, 53, 55 and 58 (pp. 45-48) and art. 38 lett. e) (p. 38): own vehicle,
  malaria zone, work outside the zone, no lodging, on call: amounts "da
  concordare", which the caller states;
- allegato 32 (p. 292): a course on a Saturday "fermo restando il
  riconoscimento della normale retribuzione", without the overtime rate.

Level 6 with one scatto: 2,011.23 + 529.63 = 2,540.86 of the elements 1 to 5,
2,589.74 a month with the EDR and the scatto.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.events import (
    TrainingHoursEvent,
    TravelAllowanceEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine.pay_item.facade import TravelAllowanceItem

pytestmark = pytest.mark.census("edilizia-ance-impiegati")

_DAY, _HIRED = date(2026, 5, 6), date(2020, 3, 1)
_MONTH = Decimal("2589.74")


def _run(
    *events: WorkEvent,
    elements: tuple[IndividualElement, ...] = (),
    run: PayrollRun | None = None,
    quadro: bool = False,
) -> PeriodResult:
    run = run or PayrollRun.regular(2026, 5)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 27),
            employment=Employment(
                ccnl_id="edilizia-ance-impiegati",
                level_code="7" if quadro else "6",
                category=WorkerCategory.QUADRO if quadro else WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset({"quadro"} if quadro else ()),
                full_time_week_days=5,
                individual_elements=elements,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(2026),
        )
    )


def _travel_item(result: PeriodResult) -> TravelAllowanceItem:
    items = [i for i in result.pay_items if "_evt" in i.item_id]
    assert len(items) == 1
    return items[0]  # type: ignore[return-value]


def _transfer(dependants: int, children: int) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        _DAY,
        1,
        True,
        "none",
        relocation=True,
        dependants=dependants,
        dependent_children=children,
    )


@pytest.mark.parametrize(
    ("dependants", "children", "amount", "exempt"),
    [
        pytest.param(0, 0, "1270.43", "635.22", id="alone"),
        pytest.param(1, 0, "3128.34", "1549.37", id="spouse"),
        pytest.param(1, 2, "4303.31", "1549.37", id="family"),
    ],
)
def test_a_transfer(dependants: int, children: int, amount: str, exempt: str) -> None:
    """Half of 2,540.86; the whole and 40 hours of 173 for each member."""
    result = _run(_transfer(dependants, children))
    item = _travel_item(result)

    assert (item.amount, item.exempt_amount) == (Decimal(amount), Decimal(exempt))
    assert tfr_quota(result) <= tfr_quota(_run())


@pytest.mark.parametrize(
    ("dependants", "amount"),
    [pytest.param(0, "1454.27", id="alone"), pytest.param(1, "3581.02", id="spouse")],
)
def test_the_transfer_of_a_quadro_counts_the_function_allowance(
    dependants: int, amount: str
) -> None:
    """2,234.71 + 533.82 + 140.00 = 2,908.53: the half, or 1 + 40/173 of it."""
    result = _run(_transfer(dependants, 0), quadro=True)

    assert _travel_item(result).amount == Decimal(amount)


def test_the_superminimo_is_in_the_month_of_a_transfer() -> None:
    """300.00 a month, 150.00 more; the vehicle's 120.00 is not an element."""
    own = (
        IndividualElement("superminimo", Decimal(300)),
        IndividualElement("vehicle", Decimal(120), extra_months=False),
    )
    result = _run(_transfer(0, 0), elements=own)

    assert _travel_item(result).amount == Decimal("1420.43")


@pytest.mark.parametrize(
    ("overnight", "refunded", "expenses", "amount"),
    [
        pytest.param(True, "both", 120, "18.00", id="night"),
        pytest.param(False, "one", 30, "4.50", id="day"),
    ],
)
def test_a_trasferta_adds_a_share_of_the_expenses(
    overnight: bool,
    refunded: Literal["one", "both"],
    expenses: int,
    amount: str,
) -> None:
    """15% of 120.00 of board and lodging, of 30.00 of board."""
    event = TravelAllowanceEvent(
        _DAY,
        1,
        True,
        refunded,
        overnight=overnight,
        documented_expenses=Decimal(expenses),
        hours_away=Decimal(10),
    )

    assert _run(event).period_gross - _MONTH == Decimal(amount)


def test_a_course_on_a_saturday_is_paid_at_the_normal_hour() -> None:
    """Eight hours of 2,589.74 / 173, without the 35%."""
    course = TrainingHoursEvent(date(2026, 5, 9), Decimal(8))

    assert _run(course).period_gross - _MONTH == Decimal("119.76")


@pytest.mark.parametrize(
    "code", ["own_vehicle", "malaria", "outside_zone", "no_lodging", "on_call"]
)
def test_an_agreed_amount_is_paid_with_the_month_alone(code: str) -> None:
    """100.00 a month, nothing in the premio annuo; the TFR loses the 0.50%."""
    agreed = (
        IndividualElement(code, Decimal(100), extra_months=False, tfr_relevant=False),
    )
    paid, extra = _run(elements=agreed), PayrollRun.fourteenth(2026, 6)

    assert paid.period_gross - _MONTH == Decimal(100)
    assert tfr_quota(paid) - tfr_quota(_run()) == Decimal("-0.50")
    assert _run(elements=agreed, run=extra).period_gross == _run(run=extra).period_gross
