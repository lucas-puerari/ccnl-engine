"""The next run and the remaining payments of a plan, from the facade.

Commercio level 4, 2026: the first run is January, then February.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.errors import InvalidInputError
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled()
_PLAN = year(commercio_l4())


@pytest.mark.parametrize("method", ["remaining_payments", "calculate_next_period"])
def test_a_state_of_another_type_is_refused_by_name(method: str) -> None:
    """The error names the argument and what it must be."""
    with pytest.raises(InvalidInputError) as refused:
        getattr(_ENGINE, method)(_PLAN, "may")

    assert str(refused.value) == "state must be a PeriodState; got 'may'"
    assert refused.value.field == "state"
    assert refused.value.feature == "competence_year"
