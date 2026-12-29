"""D.Lgs. 175/2023 art. 7 on the bundled spettacolo rules of 2026.

INPS circ. 56/2024 pp. 3-5: an admitted fixed term owes the IDIS of 1% and
the additional NASpI at 1.10% in place of 1.40%; a permanent worker, and a
fixed term the CCNL does not admit, keep their rates.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.fpls.models import FplsDiscontinuousWorkers
from italian_payroll_engine.contribution.fpls.rules import with_fpls_discontinuity
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm, Permanent
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.sector.models import YearRules

_WORKERS = FplsDiscontinuousWorkers(
    categories=frozenset({WorkerCategory.IMPIEGATO}),
    subsectors=frozenset({"distribuzione"}),
)
_IMPIEGATO = WorkerCategory.IMPIEGATO


def _spettacolo() -> YearRules:
    return load_year_rules(2026, TaxSector.SPETTACOLO, 20)


def test_the_bundled_regime_rates() -> None:
    """IDIS 1% and additional NASpI 1.10%, read from circ. 56/2024."""
    inps = _spettacolo().inps
    assert inps is not None
    assert inps.fpls is not None
    regime = inps.fpls.discontinuity
    assert regime is not None
    assert (regime.employer_rate, regime.fixed_term_additional_rate) == (
        Decimal("0.01"),
        Decimal("0.011"),
    )
    assert regime.provenance is not None
    location = regime.provenance.location
    assert location is not None
    assert location.source_document.document_id == "inps-circolare-56-2024"


def test_an_admitted_fixed_term_owes_the_regime() -> None:
    """The IDIS joins every employer rate outside the IVS; the NASpI is 1.10%."""
    rules = _spettacolo()
    assert rules.inps is not None
    inps = rules.inps.model_copy(
        update={
            "employer_rate_by_category": {WorkerCategory.QUADRO: Decimal("0.31")},
            "employer_fixed_term_rate_by_category": {
                WorkerCategory.OPERAIO: Decimal("0.29")
            },
        }
    )
    rules = rules.model_copy(update={"inps": inps})
    result = with_fpls_discontinuity(rules, _WORKERS, _IMPIEGATO, None, FixedTerm())
    assert result.inps is not None
    assert result.inps.employer_rate == inps.employer_rate + Decimal("0.01")
    assert result.inps.employer_ivs_rate == inps.employer_ivs_rate
    assert result.inps.employee_rate == inps.employee_rate
    assert result.inps.employer_rate_by_category == {
        WorkerCategory.QUADRO: Decimal("0.32")
    }
    assert result.inps.employer_fixed_term_rate_by_category == {
        WorkerCategory.OPERAIO: Decimal("0.30")
    }
    assert result.fixed_term_additional_rate == Decimal("0.011")
    assert result.fixed_term_renewal_increment == rules.fixed_term_renewal_increment
    assert inps.fpls is not None
    assert inps.fpls.discontinuity is not None
    assert result.fixed_term_additional_rate_provenance == (
        inps.fpls.discontinuity.provenance
    )


def test_an_admitted_subsector_owes_it_whatever_the_category() -> None:
    """Every employee of a film distribution firm is admitted."""
    rules = _spettacolo()
    result = with_fpls_discontinuity(
        rules, _WORKERS, None, "distribuzione", FixedTerm()
    )
    assert result.fixed_term_additional_rate == Decimal("0.011")


@pytest.mark.parametrize(
    ("workers", "category", "subsector", "contract"),
    [
        (_WORKERS, _IMPIEGATO, None, Permanent()),
        (_WORKERS, _IMPIEGATO, None, Apprentice(months_elapsed=3)),
        (_WORKERS, WorkerCategory.OPERAIO, "doppiaggio", FixedTerm()),
        (_WORKERS, None, None, FixedTerm()),
        (None, _IMPIEGATO, None, FixedTerm()),
    ],
)
def test_otherwise_the_rules_are_unchanged(
    workers: FplsDiscontinuousWorkers | None,
    category: WorkerCategory | None,
    subsector: str | None,
    contract: object,
) -> None:
    """Permanent, apprentice, non-admitted and CCNL without mapping."""
    rules = _spettacolo()
    assert with_fpls_discontinuity(rules, workers, category, subsector, contract) is (
        rules
    )


@pytest.mark.parametrize("sector", [TaxSector.TERZIARIO, TaxSector.LAVORO_DOMESTICO])
def test_a_sector_without_the_regime_is_unchanged(sector: TaxSector) -> None:
    """No FPLS rules (terziario) or no INPS rates at all (domestic work)."""
    rules = load_year_rules(2026, sector, 20)
    assert with_fpls_discontinuity(rules, _WORKERS, _IMPIEGATO, None, FixedTerm()) is (
        rules
    )


def test_fpls_rules_without_the_regime_are_unchanged() -> None:
    """FPLS rules whose year carries no discontinuity regime."""
    rules = _spettacolo()
    assert rules.inps is not None
    assert rules.inps.fpls is not None
    fpls = rules.inps.fpls.model_copy(update={"discontinuity": None})
    rules = rules.model_copy(
        update={"inps": rules.inps.model_copy(update={"fpls": fpls})}
    )
    assert with_fpls_discontinuity(rules, _WORKERS, _IMPIEGATO, None, FixedTerm()) is (
        rules
    )
