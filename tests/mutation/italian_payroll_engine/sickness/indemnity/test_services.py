"""The INPS rules a run cites by its contract."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    Apprentice,
    FixedTerm,
    NaspiExclusion,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.indemnity.services import (
    fixed_term_rule,
    inps_cover,
    inps_rule,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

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


_OPERAIO, _QUADRO = WorkerCategory.OPERAIO, WorkerCategory.QUADRO
_COMMERCIO = "commercio-confcommercio"
_ARTIGIANATO = "metalmeccanico-artigianato"
_NO_RATES = SimpleNamespace(inps=None)
_SECTOR = SimpleNamespace(inps=SimpleNamespace(insured_group=None))
_INSURED = SimpleNamespace(
    inps=SimpleNamespace(insured_group=SimpleNamespace(sickness_insured=True))
)
_NOT_INSURED = SimpleNamespace(
    inps=SimpleNamespace(insured_group=SimpleNamespace(sickness_insured=False))
)


@pytest.mark.parametrize(
    ("ccnl", "category", "contract", "rates", "covered"),
    [
        (_COMMERCIO, _OPERAIO, Permanent(), _NO_RATES, True),
        (_COMMERCIO, _OPERAIO, Permanent(), _SECTOR, True),
        (_COMMERCIO, _OPERAIO, Permanent(), _INSURED, True),
        (_COMMERCIO, _OPERAIO, Permanent(), _NOT_INSURED, False),
        (_COMMERCIO, _OPERAIO, FixedTerm(), _NOT_INSURED, False),
        # L. 296/2006 art. 1 c. 773: an apprentice pays and has the cover.
        (_COMMERCIO, _OPERAIO, Apprentice(3), _NOT_INSURED, True),
        # Without the group, the table: by sector, category, contract, CCNL.
        (_COMMERCIO, WorkerCategory.DIRIGENTE, Permanent(), _SECTOR, False),
        (_ARTIGIANATO, _QUADRO, Permanent(), _SECTOR, False),
        (_ARTIGIANATO, _QUADRO, Apprentice(3), _SECTOR, True),
        ("esercizi-cinematografici-anec", _QUADRO, Permanent(), _SECTOR, True),
    ],
)
def test_who_inps_covers(
    ccnl: str,
    category: WorkerCategory,
    contract: object,
    rates: SimpleNamespace,
    covered: bool,
) -> None:
    """A group without the contribution has no indemnity, an apprentice has."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=load_ccnl(ccnl), year_rules=rates),
            request=SimpleNamespace(contract_type=contract),
        ),
    )
    assert inps_cover(ctx, load_sick_pay_rates(), category) is covered


def test_a_category_not_stated_leaves_the_cover_open(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The table tells the workers of the craft firms apart by category."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=load_ccnl(_ARTIGIANATO), year_rules=_SECTOR),
            request=SimpleNamespace(contract_type=Permanent()),
        ),
    )
    rates = load_sick_pay_rates()
    covers = Mock(wraps=rates.covers)
    monkeypatch.setattr(type(rates), "covers", covers)
    assert inps_cover(ctx, rates, None) is None
    covers.assert_called_once_with(
        str(ctx.contract.ccnl.meta.tax_sector), None, "permanent", _ARTIGIANATO
    )


@pytest.mark.parametrize(
    ("regime", "key"), [(None, "bands"), ("spettacolo", "regimes[spettacolo]")]
)
def test_inps_rule_names_the_selected_table(regime: str | None, key: str) -> None:
    """The general bands and a named regime cite different rule paths."""
    rates = load_sick_pay_rates()
    ctx = cast(
        "RunContext",
        SimpleNamespace(repo=SimpleNamespace(load_sick_pay_rates=lambda: rates)),
    )
    assert inps_rule(ctx, regime) == (
        f"inps/sick-pay-rates:{key}",
        rates.for_regime(regime).bands_provenance,
    )


def test_a_missing_optional_term_table_has_no_provenance() -> None:
    """The fixed-term rule identifier remains present even without a loaded clause."""
    rates = load_sick_pay_rates().model_copy(update={"fixed_term": None})
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(contract_type=FixedTerm()),
            repo=SimpleNamespace(load_sick_pay_rates=lambda: rates),
        ),
    )
    assert fixed_term_rule(ctx) == ((_FIXED, None),)
