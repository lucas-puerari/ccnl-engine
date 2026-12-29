"""The fund rates of a provincial table take the Cassa Edile share of the CCNL."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.territorial.rules import with_territorial_elements
from tests.mutation.italian_payroll_engine.territorial.builders import (
    FAMILY,
    element,
    series,
    table,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.fund.health.models import ContractualFund

_DAY = date(2026, 3, 1)


def _ccnl(*, share: bool) -> CCNL:
    ccnl = load_ccnl("edilizia-ance")
    meta = ccnl.meta.model_copy(update={"territorial_family": FAMILY})
    parameters = ccnl.parameters
    if not share:
        parameters = parameters.model_copy(update={"cassa_edile_inps_base_share": None})
    return ccnl.model_copy(update={"meta": meta, "parameters": parameters})


def _fund(*, share: bool) -> ContractualFund:
    cassa = element(
        "cassa_contributi",
        "fund_rate",
        employer_rate=series("0.02"),
        employee_rate=series("0.005"),
    )
    outcome = with_territorial_elements(
        _ccnl(share=share),
        (table(cassa),),
        "IT-MO",
        WorkerCategory.OPERAIO,
        "1",
        _DAY,
    )
    *_, fund = outcome.ccnl.parameters.health_funds
    return fund


def test_a_fund_rate_takes_the_share_of_the_ccnl() -> None:
    """Edilizia ANCE: 15% of the shares of a table fund joins the INPS base."""
    fund = _fund(share=True)
    assert fund.code == "cassa_contributi"
    assert fund.inps_base_share == Decimal("0.15")


def test_a_ccnl_without_a_share_puts_none_in_the_base() -> None:
    """No Cassa Edile share: the fund adds nothing to the INPS base."""
    assert _fund(share=False).inps_base_share == 0


def test_the_ccnl_funds_keep_no_share() -> None:
    """Sanedil and the quota nazionale are not of the 15% of L. 166/1991."""
    funds = _ccnl(share=True).parameters.health_funds
    assert {f.code: f.inps_base_share for f in funds} == {
        "sanedil": 0,
        "quota_nazionale": 0,
    }
