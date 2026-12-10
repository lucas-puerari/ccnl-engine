"""CISOA of the agricultural bundles, operaio and apprentice.

The CISOA 1.50% sits inside the agricultural rates: the operai OTI employer
rate 25.453% (allegato 1 to INPS circ. 43/2026: 'CIS operai agricoli
1,5000' within 'Totale a carico azienda 33,9530', less INAIL 8.50) and the
apprentice employer rate 13.11% = 10% + NASpI 1.61% + CISOA 1.50% (INPS
circ. 1/2023 pp. 3, 5).  A bundle read in another INPS sector owes neither.

* Associazioni allevatori: aggregated to the agricoltura with the CISOA
  (INPS classification manual, May 2021, PDF p. 38).
* Consorzi agrari: agricoltura, no category rule; the employer's actual
  classification governs (note of the bundle).
* Sistemazioni idraulico-forestali: agricoltura by default (manual PDF
  p. 47, CSC 50102), edilizia when the employer states it (CSC 11303 of
  42.91.00, p. 159).
* Consorzi di bonifica: recorded deviation.  INPS circ. 104/2023 gives them
  CSC 20201 with FIS and CIGS and no CISOA; no sector file holds that set,
  so the bundle still reads the agricoltura and these tests pin it.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import EmployerProfile, Headcount
from ccnl_engine.agreement.facade import TaxSector
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.contribution.rate.rules import resolve_rates
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.inputs import Apprentice, Permanent
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.period.context.agreement.sector import with_employer_sector
from ccnl_engine.sector.loaders import load_year_rules
from tests.knowledge.ccnl_engine.support import regular_period

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult

_YEAR = 2026
#: Above the nine employees of the reduced apprentice rates.
_HEADCOUNT = 20
_OTI_WITH_CISOA = Decimal("0.25453")
_APPRENTICE_WITH_CISOA = Decimal("0.1311")
_CISOA = Decimal("0.0150")

_AGRICULTURAL = (
    "organizzazioni-allevatori-aia",
    "consorzi-agrari-assocap",
    "sistemazioni-idraulico-forestali-operai",
    "sistemazioni-idraulico-forestali-impiegati",
    "consorzi-di-bonifica-snebi",
)
_FORESTALI = (
    "sistemazioni-idraulico-forestali-operai",
    "sistemazioni-idraulico-forestali-impiegati",
)


def _rates(
    slug: str, stated: TaxSector | None = None
) -> tuple[Decimal, Decimal, TaxSector]:
    """Return the operaio and apprentice employer rates of a bundle.

    Returns:
        The employer rate of a permanent operaio, of an apprentice in its
        third year, and the INPS sector read.
    """
    ccnl, _ = with_employer_sector(load_ccnl(slug), stated)
    sector = ccnl.meta.tax_sector
    rules = load_year_rules(_YEAR, sector, _HEADCOUNT)
    operaio = resolve_rates(rules, Permanent(), WorkerCategory.OPERAIO)
    apprentice = resolve_rates(rules, Apprentice(months_elapsed=30), None)
    return operaio.employer_rate, apprentice.employer_rate, sector


@pytest.mark.parametrize("slug", _AGRICULTURAL)
def test_agricultural_bundle_charges_the_cisoa(slug: str) -> None:
    """Operaio and apprentice of an agricultural employer owe the CISOA."""
    operaio, apprentice, sector = _rates(slug)
    assert sector is TaxSector.AGRICOLTURA
    assert operaio == _OTI_WITH_CISOA
    assert apprentice == _APPRENTICE_WITH_CISOA
    assert apprentice - _CISOA == Decimal("0.1161")


@pytest.mark.parametrize("slug", _FORESTALI)
def test_forestali_list_agricoltura_and_edilizia(slug: str) -> None:
    """The forestali read the agricoltura by default and offer the edilizia."""
    meta = load_ccnl(slug).meta
    assert meta.inps_sectors == frozenset({TaxSector.AGRICOLTURA, TaxSector.EDILIZIA})
    assert meta.inps_sector_default is True
    _, open_sectors = with_employer_sector(load_ccnl(slug), None)
    assert open_sectors == (TaxSector.AGRICOLTURA, TaxSector.EDILIZIA)


@pytest.mark.parametrize("slug", _FORESTALI)
def test_forestali_in_edilizia_owe_no_cisoa(slug: str) -> None:
    """An employer classified in the edilizia (CSC 11303) pays its rates.

    The edilizia rates hold the CIGO and no CISOA: operaio 34.28%,
    apprentice 16.91% of contribution/2026/edilizia.json.
    """
    operaio, apprentice, sector = _rates(slug, TaxSector.EDILIZIA)
    assert sector is TaxSector.EDILIZIA
    assert operaio == Decimal("0.3428")
    assert apprentice == Decimal("0.1691")


@pytest.mark.parametrize("slug", _FORESTALI)
def test_forestali_reject_the_artigianato(slug: str) -> None:
    """The CSC 41303 is not offered: the artigianato file is not the building one."""
    with pytest.raises(InvalidInputError):
        with_employer_sector(load_ccnl(slug), TaxSector.ARTIGIANATO)


@pytest.mark.parametrize(
    "slug",
    [
        "organizzazioni-allevatori-aia",
        "consorzi-agrari-assocap",
        "consorzi-di-bonifica-snebi",
    ],
)
def test_single_sector_bundles_list_no_other_sector(slug: str) -> None:
    """Allevatori, consorzi agrari and bonifica stay in the agricoltura alone."""
    meta = load_ccnl(slug).meta
    assert meta.inps_sectors is None
    assert meta.tax_sector is TaxSector.AGRICOLTURA


def test_apprentice_notes_state_the_cisoa_once() -> None:
    """No bundle keeps the note that says the CISOA is both open and sourced."""
    for slug in _AGRICULTURAL:
        notes = load_ccnl(slug).coverage.notes
        texts = [n.text for n in notes if n.text.startswith("APPRENTICE INPS")]
        assert len(texts) == 1, slug
        assert "no source found settles" not in texts[0], slug
        assert any(n.text.startswith("INPS CLASSIFICATION") for n in notes), slug


def _forestali_run(sector: TaxSector | None) -> PeriodResult:
    """Run March for a forestali operaio O3 of an employer of 20.

    Returns:
        The engine result of the run.
    """
    employer = EmployerProfile(
        provincial_pay_element=False, headcount=Headcount(20), inps_sector=sector
    )
    return regular_period(
        ccnl_id=_FORESTALI[0], level_code="O3", employer=employer, month=3
    )


def _ivs_employer_rate(result: PeriodResult) -> Decimal:
    (ivs,) = [
        c for c in result.contribution_breakdown.components if c.name == "ivs_employer"
    ]
    return ivs.rate


def test_forestali_unstated_sector_reads_agricoltura_with_a_notice() -> None:
    """Without a stated sector the run reads the agricoltura, not blocked."""
    result = _forestali_run(None)
    (notice,) = [i for i in result.notices if i.code == "inps_sector_unknown"]
    assert "agricoltura" in notice.message
    assert not any("inps_sector" in b.detail for b in result.blockers)
    stated = _forestali_run(TaxSector.AGRICOLTURA)
    assert result.contribution_breakdown == stated.contribution_breakdown
    assert _ivs_employer_rate(result) == Decimal("0.2166")


def test_forestali_edilizia_run_reads_the_edilizia() -> None:
    """A stated edilizia runs end to end on the FPLD rates, no agricultural zone."""
    result = _forestali_run(TaxSector.EDILIZIA)
    assert not [i for i in result.notices if i.code == "inps_sector_unknown"]
    assert not any("agricultural_zone" in b.detail for b in result.blockers)
    assert _ivs_employer_rate(result) == Decimal("0.2381")
