"""Poste arts. 79 and 85, annexes 14 and 21: health, pension and meals.

Art. 79 B VI, p. 149: 17.60 euro a month, "interamente a carico dell'Azienda",
due in the absences too (p. 243), with 10% of solidarity by law.  Annex 21, p.
210, paid by the worker: 10.25 for the plan Plus, 41.77 for the family.  Annex
14, p. 185: 2.3% of the pay of the TFR, 2.5% from September 2026, for the
members of Fondoposte.  Art. 85, p. 152: a ticket of 6.70 from September 2026.

Level C: August 2026 1,906.42, x 2.3% = 43.85; September 1,957.42, x 2.5% =
48.94; the 1% of the worker 19.06 and 19.57.  Twenty tickets: 134.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    PensionFundEnrolment,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("poste-italiane-k700")

_AGREEMENT = "poste-italiane-k700"
_WORKER = {"level_code": "C", "category": WorkerCategory.IMPIEGATO}
_UNPAID = AbsenceEvent(
    date(2026, 9, 1),
    Decimal("158.4"),
    end_date=date(2026, 9, 30),
    no_pay_due=True,
    suspends_accrual=True,
)


@pytest.mark.parametrize(
    "events", [(), (_UNPAID,)], ids=["ordinary-month", "unpaid-month"]
)
def test_the_health_fund_of_the_company(events: tuple[AbsenceEvent, ...]) -> None:
    """Art. 79 B VI and annex 21: 17.60 and 1.76, without pay too."""
    result = run("regular", 9, ccnl=_AGREEMENT, events=events, employment=_WORKER)
    assert amount(result, "poste_vita_2026-09-regular_er") == Decimal("17.60")
    assert amount(result, "poste_vita_2026-09-regular_solidarity") == Decimal("1.76")


def test_the_plans_the_worker_adds() -> None:
    """Annex 21, p. 210: 10.25 and 41.77 withheld."""
    plans = frozenset({"poste_vita_plus", "poste_vita_famiglia_plus"})
    result = run(
        "regular", 9, ccnl=_AGREEMENT, employment={**_WORKER, "fund_opt_ins": plans}
    )
    assert amount(result, "poste_vita_plus_2026-09-regular_emp") == Decimal("10.25")
    family = amount(result, "poste_vita_famiglia_plus_2026-09-regular_emp")
    assert family == Decimal("41.77")


@pytest.mark.parametrize(
    ("month", "employer", "worker"),
    [(8, "43.85", "19.06"), (9, "48.94", "19.57")],
    ids=["august", "september"],
)
def test_the_pension_fund_of_a_member(month: int, employer: str, worker: str) -> None:
    """Annex 14: 2.3% and, from September 2026, 2.5%."""
    enrolment = PensionFundEnrolment(
        fund_code="FONDOPOSTE", employee_rate=Decimal("0.01"), tfr_to_fund=True
    )
    result = run(
        "regular",
        month,
        ccnl=_AGREEMENT,
        employment={**_WORKER, "pension_fund": enrolment},
    )
    run_id = f"2026-{month:02d}-regular"
    assert amount(result, f"pension_fund_employer_{run_id}") == Decimal(employer)
    assert amount(result, f"pension_fund_employee_{run_id}") == Decimal(worker)


@pytest.mark.parametrize(("month", "paid"), [(8, "126.00"), (9, "134.00")])
def test_twenty_meal_tickets(month: int, paid: str) -> None:
    """Art. 85 c. I: 20 x 6.30 and, from September 2026, 20 x 6.70."""
    result = run(
        "regular",
        month,
        ccnl=_AGREEMENT,
        employment=_WORKER,
        facts={"meal_benefit_days": 20},
    )
    (item,) = [i for i in result.pay_items if i.kind == "welfare_item"]
    assert item.amount == Decimal(paid)


@pytest.mark.parametrize(
    ("contract", "trial", "charged"),
    [
        (Apprentice(months_elapsed=10), None, True),
        (
            FixedTerm(planned_months=12, term_ends_on=date(2027, 7, 31)),
            None,
            False,
        ),
        (None, date(2026, 10, 31), False),
    ],
    ids=["apprentice", "fixed-term", "trial"],
)
def test_who_is_in_the_health_fund(
    contract: Apprentice | FixedTerm | None, trial: date | None, *, charged: bool
) -> None:
    """Art. 79 B III, p. 149: permanent staff and apprentices, after the trial."""
    start = date(2026, 8, 1)
    result = run(
        "regular",
        9,
        hired=start,
        ccnl=_AGREEMENT,
        period=EmploymentPeriod(start, None, probation_until=trial),
        employment=_WORKER | ({} if contract is None else {"contract_type": contract}),
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("regular_er")]
    assert (Decimal("17.60") in paid) is charged
