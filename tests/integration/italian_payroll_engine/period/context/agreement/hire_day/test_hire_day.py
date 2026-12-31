"""A first month reads the CCNL tables on the hire day when the month has none.

Università ARAN, Tecnologi: the table of the sequenza contrattuale of 24
February 2026 starts on 25 February at 2,750.00 a month.  A Tecnologo hired
on 25 February is paid the days from the hire under it: by_30, the 25th to
the end of the month runs to day 30, six days, 2,750.00 x 6 / 30 = 550.00.
A hire in January, before any table, keeps the missing-rule error.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PeriodResult
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.context.models import TemporalContext
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.period.context.agreement.hire_day.rules import (
    from_the_hire_day,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

_CCNL = "universita-tecnologi-aran"


def _first_month(hired: date) -> PeriodResult:
    employment = Employment(
        ccnl_id=_CCNL,
        level_code="TECNOLOGO",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired),
        seniority=new_hire(2026),
        pension_fund=NoPensionFund(),
        roles=frozenset(),
    )
    return regular_period(
        ccnl_id=_CCNL, level_code="TECNOLOGO", month=hired.month, employment=employment
    )


def test_a_hire_on_the_first_day_of_the_table_is_paid_its_days() -> None:
    """Six thirtieths give 550.00; less 550.00 x .80 x .025 gives 539.00."""
    result = _first_month(date(2026, 2, 25))
    (decision,) = [d.inputs for d in result.decisions if d.capability == "base_salary"][
        :1
    ]

    assert result.period_gross == Decimal("539.00")
    assert (decision["divisor_method"], decision["payable_days"]) == ("by_30", "6")


def test_a_month_before_any_table_is_still_refused() -> None:
    """Hired on 25 January: the CCNL has no Tecnologo table yet."""
    with pytest.raises(MissingRuleError, match="starts on 2026-02-25"):
        _first_month(date(2026, 1, 25))


def test_a_hire_after_the_month_moves_nothing() -> None:
    """A context of February and a hire in March: the first of February stays."""
    level = load_ccnl(_CCNL).level_by_code("TECNOLOGO")
    february = TemporalContext.from_period(2026, 2, date(2026, 2, 28))

    moved = from_the_hire_day(february, level, EmploymentPeriod(date(2026, 3, 2)))

    assert moved == february
