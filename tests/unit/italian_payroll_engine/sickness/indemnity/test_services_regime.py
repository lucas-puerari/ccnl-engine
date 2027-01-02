"""A CCNL that names a regime the INPS table does not hold."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.sickness.indemnity.services import inps_rates

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_an_unknown_regime_names_the_ccnl_and_the_field() -> None:
    """Broken data, not a missing fact."""
    ctx = SimpleNamespace(
        repo=bundled_repository(),
        contract=SimpleNamespace(ccnl=load_ccnl("commercio-confcommercio")),
    )

    with pytest.raises(DataIntegrityError) as raised:
        inps_rates(cast("RunContext", ctx), "nowhere")

    assert str(raised.value) == (
        "ccnl/commercio-confcommercio: work_rules.sickness_rules.inps_regime "
        "'nowhere' is not a regime of the INPS sick-pay rates"
    )
