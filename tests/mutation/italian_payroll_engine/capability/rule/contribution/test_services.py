"""The INPS rules a run reads besides the rates of its sector."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.capability.rule.contribution.services import (
    insured_group_rules,
    sick_pay_supplement_rules,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.contribution.insured_group.models import with_insured_group
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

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


_REGIME = "pubblici_esercizi"


def _regime_ctx(
    regime: str | None = _REGIME,
    *,
    work: bool = True,
    rules: bool = True,
    inps: object = _INPS,
    regimes: tuple[object, ...] = (),
) -> RunContext:
    sickness = SimpleNamespace(inps_regime=regime) if rules else None
    ccnl = SimpleNamespace(
        work_rules=SimpleNamespace(sickness_rules=sickness) if work else None
    )
    rates = SimpleNamespace(regimes=regimes)
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=ccnl, year_rules=SimpleNamespace(inps=inps)),
            repo=SimpleNamespace(load_sick_pay_rates=lambda: rates),
        ),
    )


def _regime(name: str, *, additional: bool) -> SimpleNamespace:
    return SimpleNamespace(id=name, additional_contribution=additional)


def test_a_regime_reads_its_supplement() -> None:
    """The record of the year, for a regime that owes one or is not listed."""
    name = f"inps/2026:inps.sick_pay_supplements[{_REGIME}]"
    record = _INPS.sick_pay_supplements[_REGIME].provenance
    other = _regime("other", additional=False)
    for regimes in ((), (other,), (other, _regime(_REGIME, additional=True))):
        ctx = _regime_ctx(regimes=regimes)
        assert sick_pay_supplement_rules(ctx, "inps/2026") == ((name, record),)


def test_a_supplement_the_year_lacks_has_no_record() -> None:
    """The rule is named without a source."""
    assert sick_pay_supplement_rules(_regime_ctx("missing"), "inps/2026") == (
        ("inps/2026:inps.sick_pay_supplements[missing]", None),
    )


@pytest.mark.parametrize(
    "ctx",
    [
        _regime_ctx(None),
        _regime_ctx(work=False),
        _regime_ctx(rules=False),
        _regime_ctx(inps=None),
        _regime_ctx(regimes=(_regime(_REGIME, additional=False),)),
    ],
    ids=["no-regime", "no-work", "no-rules", "no-rates", "owes-none"],
)
def test_no_supplement_is_read(ctx: RunContext) -> None:
    """No regime, no rates of the year, or a regime that owes none."""
    assert sick_pay_supplement_rules(ctx, "inps/2026") == ()
