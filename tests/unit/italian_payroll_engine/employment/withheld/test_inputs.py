"""The sums withheld on a title of the worker are checked where stated."""

from __future__ import annotations

from typing import cast

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.employment.withheld.inputs import WithheldSums
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.period.requests import PeriodCalculationRequest


def test_nothing_is_withheld_unless_stated() -> None:
    """Empty lists are kept as tuples."""
    sums = WithheldSums(
        personal_withholdings=cast("tuple[()]", []), tax_returns=cast("tuple[()]", [])
    )

    assert sums == WithheldSums()
    assert (sums.personal_withholdings, sums.tax_returns) == ((), ())
    assert (sums.union_dues_from, sums.union_dues_amount) == (None, None)


@pytest.mark.parametrize("name", ["personal_withholdings", "tax_returns"])
def test_the_employment_checks_what_it_inherits(name: str) -> None:
    """An item of another type is refused under the field of the employment."""
    with pytest.raises(InvalidInputError) as caught:
        Employment("ccnl", "A4", Permanent(), **{name: ("x",)})  # type: ignore[arg-type]

    assert caught.value.field is not None
    assert caught.value.field.startswith(f"Employment.{name}")
    assert issubclass(PeriodCalculationRequest, WithheldSums)
