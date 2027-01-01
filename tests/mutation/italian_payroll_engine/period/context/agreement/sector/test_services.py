"""Tests for the INPS sector the employer is classified in (art. 49 L. 88/1989).

Industria and terziario differ only by the activity of the firm, unless the
CCNL holds a solidarity fund or a CIGO activity of its own; an artisan CCNL
is also applied by firms INPS puts in either.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.agreement.facade import CCNL, TaxSector
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerActivity
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.context.agreement.sector.services import (
    _own_sectors,
    with_employer_sector,
)

_ARTISAN = "panificazione-artigianato-confartigianato"
_BOTH = frozenset({TaxSector.INDUSTRIA, TaxSector.TERZIARIO})


def _ccnl(
    sector: TaxSector,
    *,
    fund: bool = False,
    cigo: EmployerActivity | None = None,
    listed: tuple[TaxSector, ...] | None = None,
) -> CCNL:
    """Return a bundled CCNL with the classification facts replaced.

    Returns:
        The artisan bakers' CCNL, with or without its solidarity fund.
    """
    ccnl = load_ccnl(_ARTISAN)
    held = ccnl.parameters.solidarity_fund
    assert held is not None
    return ccnl.model_copy(
        update={
            "meta": ccnl.meta.model_copy(
                update={
                    "tax_sector": sector,
                    "cigo_activity_default": cigo,
                    "inps_sectors": listed,
                }
            ),
            "parameters": ccnl.parameters.model_copy(
                update={"solidarity_fund": held if fund else None}
            ),
        }
    )


@pytest.mark.parametrize(
    ("sector", "fund", "cigo", "allowed"),
    [
        (TaxSector.INDUSTRIA, False, None, _BOTH),
        (TaxSector.TERZIARIO, False, None, _BOTH),
        (TaxSector.INDUSTRIA, True, None, {TaxSector.INDUSTRIA}),
        (TaxSector.CREDITO, False, None, {TaxSector.CREDITO}),
        (TaxSector.ARTIGIANATO, True, None, {TaxSector.ARTIGIANATO, *_BOTH}),
        (
            TaxSector.ARTIGIANATO,
            False,
            EmployerActivity.CONSTRUCTION,
            {TaxSector.ARTIGIANATO},
        ),
    ],
    ids=[
        "industria",
        "terziario",
        "own-fund",
        "other-sector",
        "artisan",
        "own-cigo",
    ],
)
def test_the_sectors_an_employer_may_state(
    sector: TaxSector,
    fund: bool,
    cigo: EmployerActivity | None,
    allowed: set[TaxSector],
) -> None:
    """By the classification facts of the CCNL."""
    assert _own_sectors(_ccnl(sector, fund=fund, cigo=cigo)) == allowed


def test_a_sector_the_employers_are_not_in_is_refused_with_those_allowed() -> None:
    """The error names the input, the CCNL and its sectors in order."""
    ccnl = _ccnl(TaxSector.INDUSTRIA)

    with pytest.raises(InvalidInputError) as raised:
        with_employer_sector(ccnl, TaxSector.CREDITO)

    assert (raised.value.field, raised.value.feature, raised.value.ruleset) == (
        "EmployerProfile.inps_sector",
        "inps_employer",
        _ARTISAN,
    )
    assert (
        f"is credito, but the employers of {_ARTISAN} are classified in "
        "industria, terziario"
    ) in str(raised.value)


def test_an_artisan_firm_of_the_industria_leaves_the_artisan_fund() -> None:
    """FSBA is not owed outside the artigianato; the CCNL reads as industria."""
    read, left_open = with_employer_sector(load_ccnl(_ARTISAN), TaxSector.INDUSTRIA)

    assert read.meta.tax_sector is TaxSector.INDUSTRIA
    assert read.parameters.solidarity_fund is None
    assert left_open == ()


def test_a_listed_sector_keeps_the_fund_of_the_ccnl() -> None:
    """A CCNL of several sectors holds the fund for each it lists."""
    ccnl = _ccnl(
        TaxSector.INDUSTRIA,
        fund=True,
        listed=(TaxSector.INDUSTRIA, TaxSector.TERZIARIO),
    )

    read, _ = with_employer_sector(ccnl, TaxSector.TERZIARIO)

    assert read.meta.tax_sector is TaxSector.TERZIARIO
    assert read.parameters.solidarity_fund == ccnl.parameters.solidarity_fund
