"""The totals a comparison may ask for."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.comparison.totals.models import TOTALS
from italian_payroll_engine.comparison.totals.services import compare_totals
from italian_payroll_engine.errors import InvalidInputError
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


@pytest.fixture(scope="module")
def result() -> PeriodResult:
    """Return a plain Commercio month.

    Returns:
        The run to compare.
    """
    return commercio_run()


@pytest.mark.parametrize(
    ("expected", "reason"),
    [({}, "no total to compare"), ({"no_such": Decimal(1)}, "not a total: no_such")],
)
def test_no_total_or_an_unknown_one_is_refused(
    result: PeriodResult, expected: dict[str, Decimal], reason: str
) -> None:
    """The field is ``expected`` and the message lists the totals."""
    with pytest.raises(InvalidInputError, match=reason) as caught:
        compare_totals(result, expected)

    assert (caught.value.field, caught.value.feature) == (
        "expected",
        "compare_totals",
    )
    assert ", ".join(TOTALS) in str(caught.value)
