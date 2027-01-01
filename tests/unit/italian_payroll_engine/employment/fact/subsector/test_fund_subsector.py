"""The missing sub-sector of a firm whose INPS sector has funds of its own."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.subsector.validators import (
    fund_subsector_issue,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CRAFT = TaxSector.ARTIGIANATO


def _ctx(
    sector: TaxSector | None,
    subsector: str | None = None,
    funds: tuple[tuple[str, frozenset[str]], ...] = (
        ("sanilog", frozenset()),
        ("ebna", frozenset({"artigianato"})),
        ("sanarti", frozenset({"artigianato", "other"})),
    ),
) -> RunContext:
    health = tuple(SimpleNamespace(code=c, subsectors=s) for c, s in funds)
    parameters = SimpleNamespace(health_funds=health)
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                employer=SimpleNamespace(inps_sector=sector, subsector=subsector)
            ),
            contract=SimpleNamespace(ccnl=SimpleNamespace(parameters=parameters)),
        ),
    )


def test_the_issue_names_the_funds_of_the_sub_sector() -> None:
    """Blocking, on the sub-sector, with the funds of the section alone."""
    issue = fund_subsector_issue(_ctx(_CRAFT))

    assert issue is not None
    assert issue.code == "fund_subsector_unknown"
    assert issue.capability == "contractual_funds"
    assert issue.message == (
        "the CCNL gives the firms of the sub-sector artigianato funds of their "
        "own (ebna, sanarti) and the employer, of the INPS sector artigianato, "
        "does not state its sub-sector: the funds shown are those of the main "
        "sector; state EmployerProfile.subsector"
    )
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == "subsector"
    assert issue.blocks


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(_CRAFT, "artigianato"),
        _ctx(None),
        _ctx(TaxSector.INDUSTRIA),
        _ctx(_CRAFT, funds=(("sanarti", frozenset()),)),
    ],
    ids=["stated", "no-sector", "another-sector", "no-fund-apart"],
)
def test_no_issue(ctx: RunContext) -> None:
    """The sub-sector is stated, or the sector has no fund of its own."""
    assert fund_subsector_issue(ctx) is None
