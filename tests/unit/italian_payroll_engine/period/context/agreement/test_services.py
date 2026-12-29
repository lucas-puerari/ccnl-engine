"""Unit tests for the INPS sector the employer states for a CCNL."""

from __future__ import annotations

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.context.agreement.services import (
    with_employer_sector,
)

_LOGISTICA = load_ccnl("logistica-trasporto-confetra")
_METAL = load_ccnl("metalmeccanico-federmeccanica")


def test_a_single_sector_ccnl_needs_no_stated_sector() -> None:
    """A CCNL of one sector is read in it and leaves nothing open."""
    assert with_employer_sector(_METAL, None) == (_METAL, ())


def test_a_ccnl_of_several_sectors_leaves_them_open_when_none_is_stated() -> None:
    """Logistica reads the industria and names its three sectors as open."""
    ccnl, open_sectors = with_employer_sector(_LOGISTICA, None)

    assert ccnl is _LOGISTICA
    assert open_sectors == (
        TaxSector.ARTIGIANATO,
        TaxSector.INDUSTRIA,
        TaxSector.TERZIARIO,
    )


def test_the_stated_sector_replaces_the_sector_of_the_ccnl() -> None:
    """A spedizioniere is read in the terziario; nothing stays open."""
    ccnl, open_sectors = with_employer_sector(_LOGISTICA, TaxSector.TERZIARIO)

    assert ccnl.meta.tax_sector is TaxSector.TERZIARIO
    assert ccnl.levels == _LOGISTICA.levels
    assert open_sectors == ()


def test_the_sector_of_the_ccnl_keeps_the_ccnl() -> None:
    """Stating the sector the CCNL already reads changes nothing."""
    assert with_employer_sector(_LOGISTICA, TaxSector.INDUSTRIA) == (_LOGISTICA, ())
    assert with_employer_sector(_METAL, TaxSector.INDUSTRIA) == (_METAL, ())


@pytest.mark.parametrize(
    ("ccnl_id", "sector"),
    [
        ("commercio-confcommercio", TaxSector.INDUSTRIA),
        ("metalmeccanico-federmeccanica", TaxSector.TERZIARIO),
        ("acconciatura-estetica-confartigianato", TaxSector.TERZIARIO),
        ("pulizia-artigianato-confartigianato", TaxSector.INDUSTRIA),
    ],
)
def test_a_firm_states_the_sector_of_its_activity(
    ccnl_id: str, sector: TaxSector
) -> None:
    """Art. 49 L. 88/1989: the activity decides; outside the crafts no FSBA."""
    own = load_ccnl(ccnl_id)
    ccnl, open_sectors = with_employer_sector(own, sector)

    assert ccnl.meta.tax_sector is sector
    assert ccnl.parameters.solidarity_fund is None
    assert ccnl.levels == own.levels
    assert open_sectors == ()


@pytest.mark.parametrize(
    ("ccnl_id", "sector"),
    [
        ("logistica-trasporto-confetra", TaxSector.PUBBLICA_AMMINISTRAZIONE),
        # The CCNL holds no FSBA, which an artisan firm owes.
        ("metalmeccanico-federmeccanica", TaxSector.ARTIGIANATO),
        ("commercio-confcommercio", TaxSector.EDILIZIA),
        # A wage-integration fund of the activity itself.
        ("studi-professionali-confprofessioni", TaxSector.INDUSTRIA),
        # The building crafts are under the CIGO.
        ("edilizia-artigianato-cna", TaxSector.TERZIARIO),
        ("operai-agricoli-florovivaisti", TaxSector.INDUSTRIA),
    ],
)
def test_a_sector_the_employers_cannot_be_in_is_rejected(
    ccnl_id: str, sector: TaxSector
) -> None:
    """No caller can move a run to a sector the employers are not in."""
    with pytest.raises(InvalidInputError, match="inps_sector"):
        with_employer_sector(load_ccnl(ccnl_id), sector)
