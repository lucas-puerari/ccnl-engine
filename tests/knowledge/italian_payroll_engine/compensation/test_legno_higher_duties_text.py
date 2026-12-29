"""Higher duties of Legno impiegati and intermedi, paid for their days.

CCNL Legno arredamento Federlegno, art. 102 (impiegati) and art. 86
(intermedi): "deve essere corrisposto un compenso d'importo non inferiore
alla differenza tra la retribuzione base (minimo tabellare più contingenza)
della sua categoria e quella della categoria superiore".  The bundle pays the
minimo tabellare as the base salary and the frozen contingenza as an
allowance of each level: a month split by level pays both at the higher
level for the days of the higher duties, the difference the clause sets.

March 2026, higher duties from the 10th to the 20th: 7, 10 and 9 days of a
Monday-to-Saturday week, each stretch at 1/26 and rounded to the cent.
- impiegato AS2 to AS3: base 1705.36 x 7/26 + 1795.17 x 10/26 + 1705.36 x
  9/26 = 459.14 + 690.45 + 590.32 = 1739.91; contingenza 518.45 and 521.02,
  139.58 + 200.39 + 179.46 = 519.43;
- intermedio AC1 to AC2 (art. 99 places the intermedi at AC1 and AC2): base
  459.14 + 724.48 + 590.32 = 1773.94; contingenza 518.45 and 522.41, 139.58
  + 200.93 + 179.46 = 519.97.
The EDR, 10.33 at every level, does not change.  Passing to the higher
category after three months is a new level the caller states.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.pay_item.models import (
    BaseSalaryEarning,
    FixedAllowanceEarning,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_CCNL = "legno-arredamento-federlegno"


def _pay(
    level: str, category: WorkerCategory, segments: tuple[MonthSegment, ...] = ()
) -> dict[str, Decimal]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_CCNL,
            level_code=level,
            category=category,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            month_segments=segments,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return {
        "BASE" if isinstance(i, BaseSalaryEarning) else i.allowance_code: i.amount
        for i in result.pay_items
        if isinstance(i, (BaseSalaryEarning, FixedAllowanceEarning))
    }


@pytest.mark.parametrize(
    ("category", "lower", "higher", "base", "contingenza"),
    [
        (
            WorkerCategory.IMPIEGATO,
            "AS2",
            "AS3",
            ("1705.36", "1795.17", "1739.91"),
            ("518.45", "521.02", "519.43"),
        ),
        (
            WorkerCategory.OPERAIO,
            "AC1",
            "AC2",
            ("1705.36", "1883.66", "1773.94"),
            ("518.45", "522.41", "519.97"),
        ),
    ],
    ids=[f"{_CCNL}-impiegato", f"{_CCNL}-intermedio"],
)
def test_the_month_pays_base_and_contingenza_of_the_higher_level(
    category: WorkerCategory,
    lower: str,
    higher: str,
    base: tuple[str, str, str],
    contingenza: tuple[str, str, str],
) -> None:
    """The month of the lower level, of the higher one, and split by both."""
    split = (
        MonthSegment(date(2026, 3, 1), lower),
        MonthSegment(date(2026, 3, 10), higher),
        MonthSegment(date(2026, 3, 21), lower),
    )
    months = (
        _pay(lower, category),
        _pay(higher, category),
        _pay(lower, category, split),
    )

    assert tuple(m["BASE"] for m in months) == tuple(Decimal(v) for v in base)
    assert tuple(m["CONTINGENZA"] for m in months) == tuple(
        Decimal(v) for v in contingenza
    )
    assert {m["EDR"] for m in months} == {Decimal("10.33")}
