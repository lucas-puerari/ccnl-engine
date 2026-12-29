"""An insured absence of a worker paid by the hour deducts nothing.

The run pays such a worker the hours worked alone (``hourly_pay``): the
days of a maternity leave are not among them, so deducting them again
would take them twice.  An operaio agricolo a tempo determinato of the
cooperative agricole is paid by the hour; the same worker permanent is
paid by the month, and the leave deducts its days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    WorkEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.legal_scenario


_EVENTS: dict[str, WorkEvent] = {
    "maternity": MaternityLeaveEvent(date(2026, 3, 16), date(2026, 7, 31)),
    "paternity": PaternityLeaveEvent((date(2026, 3, 16), date(2026, 3, 17))),
    "permit": DisabilityPermitEvent((date(2026, 3, 16),)),
    "injury": WorkInjuryEvent(date(2026, 3, 16), date(2026, 3, 31)),
}


@pytest.mark.parametrize("kind", sorted(_EVENTS))
@pytest.mark.parametrize(
    ("contract", "deducted"),
    [(FixedTerm(), False), (Permanent(), True)],
    ids=["by_the_hour", "by_the_month"],
)
def test_an_insured_absence_deducts_only_a_monthly_pay(
    kind: str, contract: FixedTerm | Permanent, deducted: bool
) -> None:
    """Absence from 16 March 2026; 80 hours worked before it."""
    employment = Employment(
        ccnl_id="cooperative-consorzi-agricoli",
        level_code="5",
        category=WorkerCategory.OPERAIO,
        seniority=SeniorityFact.since(
            date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        contract_type=contract,
        roles=frozenset(),
    )

    result = regular_period(
        employment=employment,
        month=3,
        current_year=employment_only(),
        ordinary_hours_worked=ContributableHours(Decimal(80)),
        events=(_EVENTS[kind],),
    )

    ids = {i.item_id for i in result.pay_items}
    assert ("2026-03-regular_evt0_abs" in ids) is deducted
