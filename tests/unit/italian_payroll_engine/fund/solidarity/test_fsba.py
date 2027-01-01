"""FSBA: a solidarity fund by headcount on top of the artigianato rates.

Regolamento FSBA of 11 September 2024 art. 3 (sha256
c345db470ee7a3427e302419a59ed5ce0733502b6a597c9f46fd5df37944b3db): 0.60%
of the INPS taxable pay up to 15 employees, 1.00% above, three quarters
employer and one quarter worker; art. 1 binds every artigianato employer,
so fixed-term workers are charged too.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import list_contracts, load_ccnl
from italian_payroll_engine.fund.solidarity.models import (
    SolidarityFund,
    SolidarityTier,
    select_solidarity_fund,
    with_solidarity_headcount,
)

_CCNL = "metalmeccanico-artigianato"


def test_every_artigianato_ccnl_has_the_fund() -> None:
    """The eight CCNL of the INPS artigianato sector charge FSBA.

    A CCNL applied by firms that are not artisan too (Comunicazione) lists
    its funds by sector: the one of the artigianato is read.
    """
    artisans = [
        str(c.ccnl_id)
        for c in list_contracts()
        if load_ccnl(str(c.ccnl_id)).meta.tax_sector == "artigianato"
    ]
    assert len(artisans) == 8
    for ccnl_id in artisans:
        ccnl = select_solidarity_fund(load_ccnl(ccnl_id), date(2026, 3, 1))
        fund = ccnl.parameters.solidarity_fund
        assert fund is not None, ccnl_id
        assert fund.code == "FSBA"
        assert fund.covers_fixed_term


def test_a_fund_without_top_up_tiers_is_left_as_it_is() -> None:
    """Only a fund on top of the sector rates by headcount is resolved."""
    ccnl = load_ccnl("bancari-abi")

    assert with_solidarity_headcount(ccnl, 50) is ccnl


def test_two_shapes_are_rejected() -> None:
    """A fund is flat, in place of the FIS or on top by headcount, never two."""
    (fund,) = load_ccnl(_CCNL).parameters.solidarity_funds
    tiers = fund.top_up_tiers
    with pytest.raises(ValidationError, match="either an employer"):
        SolidarityFund(
            code="X",
            top_up_tiers=tiers,
            wage_integration_tiers=tiers,
            provenance=fund.provenance,
        )


def test_top_up_tiers_need_one_open_tier() -> None:
    """Every headcount must fall in a tier."""
    (fund,) = load_ccnl(_CCNL).parameters.solidarity_funds
    bounded = (
        SolidarityTier(
            max_employees=15,
            employer_rate=Decimal("0.0045"),
            employee_rate=Decimal("0.0015"),
        ),
    )
    with pytest.raises(ValidationError, match="exactly one open tier"):
        SolidarityFund(code="X", top_up_tiers=bounded, provenance=fund.provenance)


def test_a_flat_fund_keeps_its_rates_whatever_the_headcount() -> None:
    """``for_headcount`` changes only a fund on top by headcount."""
    fund = load_ccnl("bancari-abi").parameters.solidarity_fund
    assert fund is not None

    assert fund.for_headcount(3) is fund
