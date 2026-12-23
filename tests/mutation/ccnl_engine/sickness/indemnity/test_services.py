"""The INPS rules a run cites by its contract."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.inputs import FixedTerm, NaspiExclusion, Permanent
from ccnl_engine.sickness.indemnity.loaders import load_sick_pay_rates
from ccnl_engine.sickness.indemnity.services import fixed_term_rule

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

_FIXED = "inps/sick-pay-rates:fixed_term"
_SEASONAL = "inps/sick-pay-rates:seasonal"


@pytest.mark.parametrize(
    ("contract", "names"),
    [
        (Permanent(), []),
        (FixedTerm(), [_FIXED]),
        (FixedTerm(peak_period=True), [_FIXED, _SEASONAL]),
        (FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL), [_FIXED, _SEASONAL]),
    ],
)
def test_a_seasonal_contract_cites_who_pays_it(
    contract: Permanent | FixedTerm, names: list[str]
) -> None:
    """D.L. 463/1983 art. 5 for every term, D.L. 663/1979 art. 1 c. 6 for a season."""
    rates = load_sick_pay_rates()
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(contract_type=contract),
            repo=SimpleNamespace(load_sick_pay_rates=lambda: rates),
        ),
    )
    rules = dict(fixed_term_rule(ctx))
    assert list(rules) == names
    assert rates.fixed_term is not None
    texts = {_FIXED: rates.fixed_term.provenance, _SEASONAL: rates.seasonal}
    assert rules == {name: texts[name] for name in names}
