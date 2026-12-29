"""What is entrusted to the worker is checked where it is stated."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.employment.duties.inputs import HigherDuties
from italian_payroll_engine.employment.entrusted.inputs import EntrustedWork
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.types import FrozenDict

_DUTIES = HigherDuties("C3", date(2026, 3, 1))


def test_the_duties_and_the_tasks_are_kept_immutable() -> None:
    """A list becomes a tuple, a dict a frozen one; nothing stated stays so."""
    listed = cast("tuple[HigherDuties, ...]", [_DUTIES])
    work = EntrustedWork(higher_duties=listed, assigned_tasks={"lifts": Decimal(1)})

    assert work.higher_duties == (_DUTIES,)
    assert isinstance(work.assigned_tasks, FrozenDict)
    assert work.assigned_tasks == {"lifts": Decimal(1)}
    empty = EntrustedWork()
    assert (empty.higher_duties, empty.service_lodging) == ((), None)
    assert empty.assigned_tasks is None


def test_the_employment_checks_what_it_inherits() -> None:
    """The field named in the error is that of the employment."""
    with pytest.raises(InvalidInputError) as tasks:
        Employment("ccnl", "A4", Permanent(), assigned_tasks={"lifts": Decimal(-1)})
    with pytest.raises(InvalidInputError) as duties:
        Employment("ccnl", "A4", Permanent(), higher_duties=(_DUTIES, _DUTIES))

    assert tasks.value.field == "Employment.assigned_tasks['lifts']"
    assert duties.value.field == "Employment.higher_duties"
    assert issubclass(PeriodCalculationRequest, EntrustedWork)
