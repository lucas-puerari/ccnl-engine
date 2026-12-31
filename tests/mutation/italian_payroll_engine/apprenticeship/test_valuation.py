"""The month from which a positive valuation ends the first period.

Lavanderie industriali art. 45, to A2: 20 months, 12 for who is found fit.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.apprenticeship.period.rules import period_index
from italian_payroll_engine.apprenticeship.valuation.rules import valuation_issue
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
)
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("lavanderie-industriali-assosistema")


def _track(valuation: int | None, *starts: int) -> ApprenticeshipUnderClassification:
    ends = [*starts[1:], None]
    return ApprenticeshipUnderClassification.model_validate({
        "name": "standard",
        "destination_levels": ["A3"],
        "valuation_months": valuation,
        "periods": [
            {"months_from": a, "months_until": b, "levels_below": len(starts) - 1 - i}
            for i, (a, b) in enumerate(zip(starts, ends, strict=True))
        ],
    })


@pytest.mark.parametrize(
    ("months", "passed", "index"),
    [
        (11, True, 0),
        (12, True, 1),
        (12, None, 0),
        (12, False, 0),
        (19, True, 1),
        (24, True, 2),
        (24, None, 2),
    ],
)
def test_the_period(months: int, passed: bool | None, index: int) -> None:
    """The valuation opens the second period only, and never goes back."""
    apprentice = Apprentice(months, valuation_passed=passed)
    assert period_index(_CCNL, _track(12, 0, 20, 24), apprentice) == index


def test_a_track_without_a_valuation() -> None:
    """The stated outcome changes nothing."""
    apprentice = Apprentice(12, valuation_passed=True)
    assert period_index(_CCNL, _track(None, 0, 20), apprentice) == 0


@pytest.mark.parametrize(
    ("valuation", "starts"), [(20, (0, 20)), (21, (0, 20)), (1, (0,))]
)
def test_the_month_falls_in_the_first_period(
    valuation: int, starts: tuple[int, ...]
) -> None:
    """A valuation that shortens nothing is a data error."""
    with pytest.raises(ValueError, match="valuation_months must fall in the first"):
        _track(valuation, *starts)


def test_the_last_and_the_first_month_admitted() -> None:
    """From 1 to the month before the end of the first period."""
    assert _track(19, 0, 20).valuation_months == 19
    assert _track(1, 0, 20).valuation_months == 1


def test_the_outcome_is_a_boolean() -> None:
    """A text is refused."""
    with pytest.raises(InvalidInputError, match="valuation_passed"):
        Apprentice(12, valuation_passed=cast("bool", "yes"))


def test_a_dual_apprentice_has_no_notice() -> None:
    """A first-level apprentice is paid on the hours of training."""
    contract = Apprentice(12, programme=ApprenticeshipProgramme.FIRST_LEVEL)
    request = SimpleNamespace(contract_type=contract)
    ctx = cast("RunContext", SimpleNamespace(request=request))
    assert valuation_issue(ctx) is None
