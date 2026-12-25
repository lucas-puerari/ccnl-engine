"""The INPS rules a run reads besides the rates of its sector."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.agreement.facade import TaxSector
from ccnl_engine.capability.rule.contribution.services import insured_group_rules
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.contribution.insured_group.models import with_insured_group
from ccnl_engine.employment.inputs import Apprentice, Permanent
from ccnl_engine.sector.loaders import load_year_rules
from ccnl_engine.types import present

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

_CCNL = load_ccnl("portieri-fabbricati-confedilizia")
_INPS = present(load_year_rules(2026, TaxSector.TERZIARIO, 5).inps)


def _ctx(
    level: str, *, contract: object = None, inps: object = _INPS, meta: object = None
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(meta=meta or _CCNL.meta),
                level=SimpleNamespace(code=level),
                year_rules=SimpleNamespace(inps=inps),
            ),
            request=SimpleNamespace(contract_type=contract or Permanent()),
        ),
    )


def test_a_porter_reads_the_column_and_the_clause() -> None:
    """The group of the rate file and the levels of the agreement."""
    rates = with_insured_group(_INPS, "fabbricati_portieri")
    assert insured_group_rules(_ctx("A3", inps=rates), "inps/2026") == (
        (
            "inps/2026:inps.insured_groups[fabbricati_portieri]",
            _INPS.insured_groups["fabbricati_portieri"].provenance,
        ),
        (
            "ccnl/portieri-fabbricati-confedilizia:meta.insured_groups",
            present(_CCNL.meta.insured_groups).provenance,
        ),
    )


@pytest.mark.parametrize(
    "case", ["cleaner", "apprentice", "no_rates", "sector_rates", "no_levels"]
)
def test_the_others_read_neither(case: str) -> None:
    """No group, the rates of the law, no INPS rates or those of the sector."""
    rates = with_insured_group(_INPS, "fabbricati_portieri")
    meta = SimpleNamespace(insured_group=lambda _: "g", insured_groups=None)
    ctx = {
        "cleaner": _ctx("B4", inps=rates),
        "apprentice": _ctx("D1", inps=rates, contract=Apprentice(months_elapsed=3)),
        "no_rates": _ctx("A3", inps=None),
        "sector_rates": _ctx("A3"),
        "no_levels": _ctx("A3", inps=rates, meta=meta),
    }[case]
    assert insured_group_rules(ctx, "inps/2026") == ()
