"""Industria turistica: the leaves INPS pays, the daily rests and the extra months.

Renewal of 21 December 2024 (scan) and text of 14 November 2016 (PDF pages).
Level C2 in September 2026: 1,706.59 a month, 9.922035 an hour over 172, a day
of INPS 1,706.59 x 14 / 12 / 30 = 66.3674.

- Renewal, p. 34: maternity and paternity "sono utili ai fini del calcolo della
  tredicesima mensilità e, a far data dal 01 luglio 2024, della quattordicesima".
- Renewal, p. 34 (parental leave): the 14th only "a far data dal 1° dicembre
  2027"; until then the month is lost.
- Renewal, p. 35, cc. 3-6: the daily rests at the whole pay, advanced by the
  employer: ten hours, 99.22 off the pay and back.
- Paternity: ten working days at 100% of INPS, 663.67, and 656.38 off the pay.
- D.L. 663/1979 art. 1 c. 6: INPS pays the seasonal worker itself.  The CCNL has
  the employer advance the indemnity and names no seasonal staff.
- 2016, art. 136, p. 135: a recall to arms has "il trattamento previsto dalla
  legge 10 giugno 1940, n. 653".  Monday 7 to Friday 11 September: 1,706.59 x 5 /
  26 = 328.19 off the pay; INPS pays the clerks itself, the employer advances the
  manual workers 328.19 x 14 / 12 = 382.89.  The TFR keeps the whole month:
  1,706.59 / 13.5 = 126.41, less 0.50% of the INPS base of 1,378, 6.89.
- Renewal, p. 34 (2): the parental leave by the hour is
  "pari alla metà dell'orario medio giornaliero", the criterion of the law.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    LeaveHours,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
)
from italian_payroll_engine.extra_month.liquidation.services import run_settlements
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.federturismo_cases import CCNL, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_DAYS = tuple(date(2026, 9, d) for d in (1, 2, 3, 4, 7, 8, 9, 10, 11, 14))
_MATERNITY = MaternityLeaveEvent(date(2026, 9, 1), date(2026, 9, 30))
_REST = NursingRestEvent(
    tuple(LeaveHours(date(2026, 9, d), Decimal(2)) for d in (7, 8, 9, 10, 11)),
    date(2026, 3, 1),
)


def _run(event: WorkEvent, **employment: object) -> PeriodResult:
    worker = {"category": WorkerCategory.IMPIEGATO, **employment}
    return run(9, events=(event,), employment=worker)


def _facts(event: WorkEvent, capability: str, **employment: object) -> tuple[str, ...]:
    """Return what the run takes off, what INPS owes and what the employer adds.

    Returns:
        The deduction, the indemnity and the integration of the decision.
    """
    result = _run(event, **employment)
    (decision,) = (d for d in result.decisions if d.capability == capability)
    kinds = ("deduction", "indemnity", "integration")
    return tuple(str(decision.inputs[kind]) for kind in kinds)


def test_the_daily_rests_are_paid_whole() -> None:
    """Ten hours of a mother in the first year."""
    assert _facts(_REST, "nursing_rests") == ("99.22", "99.22", "0")


def test_the_ten_days_of_paternity() -> None:
    """The days over 26 off the pay, those of INPS over thirty."""
    event = PaternityLeaveEvent(_DAYS)
    assert _facts(event, "paternity_leave") == ("656.38", "663.67", "0")


@pytest.mark.parametrize(
    ("event", "fourteenth"),
    [
        (_MATERNITY, 1),
        (PaternityLeaveEvent(_DAYS), 1),
        (
            ParentalLeaveEvent(
                date(2026, 9, 1),
                date(2026, 9, 30),
                date(2025, 10, 1),
                ParentalLeaveTaken(0, 0, 0),
            ),
            0,
        ),
    ],
    ids=["maternity", "paternity", "parental"],
)
def test_the_month_counts_in_the_extra_months(
    event: WorkEvent, fourteenth: int
) -> None:
    """The 13th has every month, the 14th loses the parental one to 2027."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(
            headcount=Headcount(20), subsector="strutture_alberghiere"
        ),
        period_id=PeriodId(year=2026, month=9),
        payment_date=date(2026, 9, 28),
        ccnl_id=CCNL,
        level_code="C2",
        opening_state=PeriodState.zero(),
        events=(event,),
        run=PayrollRun.regular(2026, 9),
        employment_period=EmploymentPeriod(date(2026, 9, 1), date(2026, 9, 30)),
    )
    accruals = run_settlements(request, load_ccnl(CCNL))
    assert {a.kind.value: a.accrued * a.scale for a in accruals} == {
        "thirteenth": 1,
        "fourteenth": fourteenth,
    }


@pytest.mark.parametrize(
    ("contract", "advanced"),
    [
        (FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL), "no"),
        (None, "yes"),
    ],
    ids=["seasonal", "permanent"],
)
def test_inps_pays_the_maternity_of_a_seasonal_worker(
    contract: FixedTerm | None, advanced: str
) -> None:
    """The employer of a permanent worker advances it."""
    own = {} if contract is None else {"contract_type": contract}
    result = _run(_MATERNITY, **own)
    (decision,) = (d for d in result.decisions if d.capability == "maternity_leave")
    assert decision.inputs["indemnity_advanced"] == advanced


@pytest.mark.parametrize(
    ("category", "advanced"),
    [(WorkerCategory.IMPIEGATO, []), (WorkerCategory.OPERAIO, ["382.89"])],
    ids=["clerk", "manual-worker"],
)
def test_the_recall_to_arms(category: WorkerCategory, advanced: list[str]) -> None:
    """The days off the pay, the indemnity by who pays it, the TFR whole."""
    recall = MilitaryRecallEvent(date(2026, 9, 7), date(2026, 9, 11))
    result = _run(recall, category=category)
    paid: dict[str, list[str]] = {}
    for item in result.pay_items:
        paid.setdefault(item.kind, []).append(str(item.amount))
    assert paid["absence_deduction"] == ["328.19"]
    assert paid.get("maternity_item", []) == advanced
    (quota,) = result.closing_state.accrual.tfr_quotas
    assert quota.amount == Decimal("119.52")


def test_the_parental_leave_by_the_hour_follows_the_law() -> None:
    """The CCNL sets no hours of its own to a day of leave."""
    work = load_ccnl(CCNL).work_rules
    assert work is not None
    clause = work.parental_hourly
    assert clause is not None
    assert clause.day_hours is None
    assert clause.criterion_on(date(2026, 9, 1)) is True
