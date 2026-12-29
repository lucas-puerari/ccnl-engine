"""Ristorazione collettiva: apprentices, elastic clauses, schedule, notice.

CCNL of 8 February 2018, the general part:

- art. 75 c. 1 (PDF p. 77): first-level apprentice, 50%, 50%, 65% and 70% of
  the work hours, the training at the employer at 10% (D.Lgs. 81/2015 art. 43
  c. 7); c. 3: the third level takes the percentages of art. 68;
- arts. 68 c. 1 and 74 (pp. 74 and 76): the seasonal path by its year, 95% in
  the fourth;
- art. 65 c. 3 (p. 72): the training outside the shift is paid;
- art. 60 c. 4 (p. 70): thirty days of notice at the end of the apprenticeship;
- art. 82 cc. 6-7 and art. 83 c. 2 (p. 81): 1.5% on the moved hours or 120 EUR
  a year "per quote mensili", 31.5% on the added ones;
- art. 117 cc. 7-8 (pp. 96-97): the weeks of the programme are paid by the
  contractual week, the overtime starts past the programme;
- art. 53 c. 1 (p. 56): the union dues, "non [...] inferiore all'1% della paga
  base e contingenza in atto al primo gennaio di ciascun anno e per 14
  mensilità": 1% of 1,652.69 is 16.53, in September too, at 1,692.69.

March 2026: level 4 1,652.69 (9.608663 an hour), level 5 1,543.86, level 1
2,053.87.  First level, third year, 40 hours at school, 20 of training and 100
of work: (100 x 0.65 + 20 x 0.10) / 160 = 0.41875, 692.06; third level, level
1, second year: 0.54375, 1,116.79.  Seasonal, level 5: 85% 1,312.28, 95%
1,466.67.  An apprentice in the first year is paid 1,322.15: six hours of
training outside the shift, 1,322.15 / 172 x 6 = 46.12.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.elastic_allowance.rules import ALLOWANCE_CODE
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
    TrainingHoursEvent,
)
from italian_payroll_engine.inputs import Apprentice, WeeklyHours
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, amount, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")

_HOURS = DualHours(Decimal(40), Decimal(20), Decimal(100))
_FIRST = ApprenticeshipProgramme.FIRST_LEVEL
_THIRD = ApprenticeshipProgramme.THIRD_LEVEL
_SEASONAL = "professionalizzante_stagionale"
_HALF_TIME = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


@pytest.mark.parametrize(
    ("level", "apprentice", "pay"),
    [
        ("4", Apprentice(26, programme=_FIRST, hours=_HOURS), "692.06"),
        ("1", Apprentice(13, programme=_THIRD, hours=_HOURS), "1116.79"),
        ("5", Apprentice(14, track=_SEASONAL, fixed_term=True), "1312.28"),
        ("5", Apprentice(40, track=_SEASONAL, fixed_term=True), "1466.67"),
    ],
    ids=["first-level", "third-level", "second-season", "fourth-season"],
)
def test_the_pay_of_the_other_apprentices(
    level: str, apprentice: Apprentice, pay: str
) -> None:
    """The dual apprentice by the hours, the seasonal one by the year."""
    result = run(
        3,
        ccnl=CATERING,
        employment={"level_code": level, "contract_type": apprentice},
    )
    (base,) = [i for i in result.pay_items if i.item_id.startswith("base_salary")]
    assert base.amount == Decimal(pay)


def test_the_training_outside_the_shift_is_paid() -> None:
    """Six hours at the apprentice's hour, with no premium: 46.12."""
    result = run(
        3,
        ccnl=CATERING,
        hired=date(2026, 2, 1),
        employment={
            "contract_type": Apprentice(1, track="professionalizzante"),
        },
        events=(TrainingHoursEvent(date(2026, 3, 10), Decimal(6)),),
    )
    assert amount(result, "_training") == Decimal("46.12")


def test_the_notice_at_the_end_of_the_apprenticeship() -> None:
    """Thirty days, whatever the level."""
    work = load_ccnl(CATERING).work_rules
    assert work is not None
    assert work.notice is not None
    assert work.notice.apprentice_end_days == 30


def _clause(allowance: str | None, kind: OvertimeKind) -> PeriodResult:
    elastic = None if allowance is None else Decimal(allowance)
    return run(
        3,
        ccnl=CATERING,
        employment={**_HALF_TIME, "elastic_clause_allowance": elastic},
        events=(OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=kind),),
    )


@pytest.mark.parametrize(
    ("allowance", "kind", "paid", "quota"),
    [
        (None, OvertimeKind.ELASTIC_PLACEMENT, "0.29", []),
        ("120", OvertimeKind.ELASTIC_PLACEMENT, "0", ["10.00"]),
        (None, OvertimeKind.ELASTIC_INCREASE, "25.27", []),
        ("120", OvertimeKind.ELASTIC_INCREASE, "25.27", ["10.00"]),
    ],
    ids=["moved", "moved-allowance", "added", "added-allowance"],
)
def test_the_elastic_clauses(
    allowance: str | None, kind: OvertimeKind, paid: str, quota: list[str]
) -> None:
    """Two hours: 1.5% or the allowance on the moved, 31.5% on the added."""
    items = _clause(allowance, kind).pay_items
    event = sum((i.amount for i in items if i.item_id.endswith("_evt0")), Decimal(0))
    monthly = [
        i.amount for i in items if getattr(i, "allowance_code", None) == ALLOWANCE_CODE
    ]
    assert (event, monthly) == (Decimal(paid), [Decimal(q) for q in quota])


@pytest.mark.parametrize(
    ("kind", "hours", "paid"),
    [(OvertimeKind.MULTIWEEK, 8, "0.00"), (OvertimeKind.WEEKDAY, 2, "24.98")],
    ids=["programme", "past-it"],
)
def test_the_multi_period_schedule(kind: OvertimeKind, hours: int, paid: str) -> None:
    """The programme hours add nothing, the two past it take 30%."""
    event = OvertimeEvent(date(2026, 3, 10), Decimal(hours), kind=kind)
    result = run(3, ccnl=CATERING, events=(event,))
    assert amount(result, "_evt0") == Decimal(paid)


def test_the_union_dues_are_one_per_cent_of_january() -> None:
    """16.53 off the net in September; the gross is the same."""
    plain = run(9, ccnl=CATERING)
    member = run(9, ccnl=CATERING, employment={"union_dues_from": date(2026, 1, 1)})
    assert plain.period_net - member.period_net == Decimal("16.53")
    assert plain.period_gross == member.period_gross
