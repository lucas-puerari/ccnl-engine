"""Where the individual elements of the worker enter an hourly base."""

from __future__ import annotations

import pytest

from italian_payroll_engine.working_time.hourly.components.rules import (
    counts_individual,
)
from italian_payroll_engine.working_time.supplement.models import (
    HourlyBaseMethod,
    IndividualInBase,
)


@pytest.mark.parametrize("supplement", [False, True])
@pytest.mark.parametrize(
    "method", [HourlyBaseMethod.MINIMO_TABELLARE, HourlyBaseMethod.MINIMO_E_CONTINGENZA]
)
def test_a_band_on_the_paga_base_never_holds_them(
    method: HourlyBaseMethod, *, supplement: bool
) -> None:
    """The clause of the band names the paga base: the CCNL rule gives way."""
    assert not counts_individual(IndividualInBase.INCLUDED, method, supplement)


@pytest.mark.parametrize(
    ("where", "supplement", "held"),
    [
        (IndividualInBase.INCLUDED, False, True),
        (IndividualInBase.INCLUDED, True, True),
        (IndividualInBase.HOUR_ONLY, False, True),
        (IndividualInBase.HOUR_ONLY, True, False),
        (IndividualInBase.EXCLUDED, False, False),
        (IndividualInBase.EXCLUDED, True, False),
    ],
)
def test_the_rule_of_the_ccnl_decides_elsewhere(
    where: IndividualInBase, *, supplement: bool, held: bool
) -> None:
    """A band with no method of its own follows the CCNL."""
    assert counts_individual(where, None, supplement) is held
