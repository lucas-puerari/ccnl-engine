"""Rotating shifts of the porters with lodging (Portieri art. 44 c. 9, p. 42).

27% of the monthly salario, whatever the shift: A2 in March 2026 earns
1240.42 / 208 an hour, so 208 hours of rotation take 0.27 x 1240.42 =
334.91.  Art. 44 sits in the chapter of the porters with the lodging.
"""

from datetime import date
from decimal import Decimal

import pytest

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
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import ShiftKind, ShiftWorkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.results import PeriodResult
from scripts.completeness.accepted import accepted

_CCNL = "portieri-fabbricati-confedilizia"


def _run(level: str, kind: ShiftKind, hours: Decimal) -> PeriodResult:
    event = ShiftWorkEvent(event_date=date(2026, 3, 2), hours=hours, kind=kind)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=level,
                seniority=SeniorityFact(0, date(2026, 1, 1), SenioritySource.PAYSLIP),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(events=(event,)),
        )
    )


def _shift(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.kind == "night_holiday_shift_earning"),
        Decimal(0),
    )


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize("kind", list(ShiftKind))
def test_a_month_of_rotation_takes_27_percent_of_the_salario(kind: ShiftKind) -> None:
    """208 hours, day or night: 334.91 on a salario of 1240.42."""
    assert _shift(_run("A2", kind, Decimal(208))) == Decimal("334.91")


def test_the_premium_is_on_the_salario_alone() -> None:
    """A9: 10 hours at 27% of 1361.48 / 208 = 17.67."""
    assert _shift(_run("A9", ShiftKind.DAY, Decimal(10))) == Decimal("17.67")


def test_porters_without_lodging_have_no_rotation_premium() -> None:
    """Art. 44 is in the chapter of the porters with the lodging."""
    with pytest.raises(MissingRuleError, match="day_shift"):
        _run("A1", ShiftKind.DAY, Decimal(8))


def test_shift_work_is_computed_from_the_ccnl() -> None:
    """The completeness report counts shift work as native."""
    assert accepted("shift_work", load_ccnl(_CCNL))
