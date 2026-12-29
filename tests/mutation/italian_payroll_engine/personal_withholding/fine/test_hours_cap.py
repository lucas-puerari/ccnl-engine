"""The cap of a fine in hours of pay (Terme art. 62 II b, PDF p. 61).

"multa fino a tre ore di normale retribuzione", below the four of the law.
Level 5 in March 2026: 1,464.11 / 173.33 = 8.4470 an hour, three are 25.34 and
four 33.79.  A part-time worker has the same hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent, DisciplinaryFineEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.personal_withholding.fine.models import FineCap
from italian_payroll_engine.personal_withholding.fine.rules import cap_name
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("aziende-termali-federterme")

_DAY = date(2026, 3, 10)
_ABOVE = "disciplinary_fine_above_cap"


def _run(event: WorkEvent, hours: WeeklyHours | None = None) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="5",
                category=WorkerCategory.OPERAIO,
                roles=frozenset(),
                contract_type=Permanent(),
                seniority=new_hire(),
                weekly_hours=hours,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )


@pytest.mark.parametrize(
    "hours", [None, WeeklyHours(Decimal(20))], ids=["full-time", "part-time"]
)
@pytest.mark.parametrize("absence", [None, True, False])
def test_a_fine_is_withheld_up_to_three_hours(
    absence: bool | None, hours: WeeklyHours | None
) -> None:
    """The reason of the fine changes nothing: the clause has one cap."""
    result = _run(DisciplinaryFineEvent(_DAY, Decimal(30), absence), hours)

    (decision,) = (d for d in result.decisions if d.capability == "disciplinary_fine")
    assert decision.amount == Decimal("25.34")
    assert decision.inputs == {
        "fine": Decimal(30),
        "withheld": Decimal("25.34"),
        "cap_hours": Decimal(4),
        "cap": Decimal("33.79"),
        "ccnl_cap_hours": Decimal(3),
        "ccnl_cap": Decimal("25.34"),
    }
    assert decision.source is not None
    assert decision.source.page == "61"
    issues = {i.code: i for i in result.issues if i.capability == "disciplinary_fine"}
    assert list(issues) == [_ABOVE]
    assert "exceeds 3 hours of pay, 25.34 (CCNL)" in issues[_ABOVE].message


def test_a_fine_lowers_the_net_alone() -> None:
    """20.00 within the cap: no notice, the gross and the taxes as before."""
    result = _run(DisciplinaryFineEvent(_DAY, Decimal(20)))
    plain = _run(DisciplinaryFineEvent(_DAY, Decimal("0.01")))

    assert result.period_gross == plain.period_gross == Decimal("1464.11")
    assert plain.period_net is not None
    assert result.period_net == plain.period_net - Decimal("19.99")
    assert _ABOVE not in {i.code for i in result.issues}


def test_a_suspension_of_three_days_is_an_unpaid_absence() -> None:
    """Art. 62 II c), 24 hours: 1,464.11 - 24 x 8.4470 = 1,261.38 taxed."""
    result = _run(AbsenceEvent(_DAY, Decimal(24)))

    (deduction,) = (i for i in result.pay_items if i.item_id.endswith("_evt0"))
    assert deduction.amount == Decimal("202.73")


def test_the_measure_is_one() -> None:
    """A cap states a share of a day or some hours, not both nor neither."""
    work = load_ccnl("aziende-termali-federterme").work_rules
    assert work is not None
    (cap,) = work.fine_caps
    stated = cap.model_dump()

    assert cap_name(cap) == "3 hours of pay"
    assert cap_name(FineCap(**{**stated, "hours": None, "daily_share": "0.5"})) == (
        "50% of a day of pay"
    )
    assert cap_name(cap.model_copy(update={"of_minimum": True})) == (
        "3 hours of the minimo"
    )
    share = {"hours": None, "daily_share": "0.5"}
    with pytest.raises(ValidationError, match="of_minimum is of a fine cap in hours"):
        FineCap(**{**stated, **share, "of_minimum": True})
    for wrong in ({"daily_share": "0.5"}, {"hours": None}):
        with pytest.raises(ValidationError, match="a daily_share or hours"):
            FineCap(**{**stated, **wrong})
