"""The Fondo Tesoreria does not cover some employments (L. 296/2006 c. 756)."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.severance.provision.services import tfr_treasury_fund

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _context(stated: bool | None) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(tfr_treasury_fund=stated, roles=None, events=()),
            contract=SimpleNamespace(ccnl=load_ccnl("lavoro-domestico-convivente")),
        ),
    )


@pytest.mark.parametrize("stated", [None, False])
def test_an_excluded_employment_keeps_its_tfr(stated: bool | None) -> None:
    """Nothing goes to the Fondo, stated or not."""
    assert tfr_treasury_fund(_context(stated)) is False


def test_routing_an_excluded_employment_to_the_fondo_is_refused() -> None:
    """The message names the sector and why."""
    with pytest.raises(InvalidInputError, match="does not cover the ") as refused:
        tfr_treasury_fund(_context(True))

    assert refused.value.field == "Employment.tfr_treasury_fund"
    assert "domestic employers and public administrations are excluded" in str(
        refused.value
    )
