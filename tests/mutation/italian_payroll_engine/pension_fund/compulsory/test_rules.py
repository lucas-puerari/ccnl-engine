"""The firm share of a pension fund beside a compulsory fund."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.health.models import ContractualFund
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.pension_fund.compulsory.rules import beside_compulsory

if TYPE_CHECKING:
    from italian_payroll_engine.pension_fund.rules import PensionFundTerms
    from italian_payroll_engine.period.context.services import RunContext


@dataclass(frozen=True)
class _Terms:
    fund: SimpleNamespace
    employer_rate: Decimal = Decimal("0.01")


def _context(
    sector: TaxSector, category: WorkerCategory, until: date | None = None
) -> RunContext:
    ccnl = load_ccnl("logistica-trasporto-confetra")
    return cast(
        "RunContext",
        SimpleNamespace(
            worker_category=category,
            contract=SimpleNamespace(
                ccnl=ccnl,
                level=ccnl.level_by_code("3"),
                tctx=SimpleNamespace(competence=date(2026, 6, 1)),
            ),
            request=SimpleNamespace(
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    date(2026, 5, 1), None, probation_until=until
                ),
                fund_opt_ins=None,
                work_province=None,
                weekly_hours=None,
                employer=EmployerProfile(headcount=Headcount(20), inps_sector=sector),
            ),
        ),
    )


def _rate(ctx: RunContext, code: str = "PRIAMO") -> Decimal:
    terms = cast("PensionFundTerms", _Terms(SimpleNamespace(code=code)))
    return beside_compulsory(ctx, terms).employer_rate


@pytest.mark.parametrize("until", [None, date(2026, 7, 31)])
def test_the_firm_owes_none_to_who_the_other_fund_covers(until: date | None) -> None:
    """In the probation too: the FASC goes back to the hire."""
    staff = _context(TaxSector.TERZIARIO, WorkerCategory.IMPIEGATO, until)

    assert _rate(staff) == 0
    assert _rate(staff, "OTHER") == Decimal("0.01")


def _with_fund(**rules: object) -> RunContext:
    """Build a context with the requested coverage rules.

    Returns:
        A context with a compulsory fund in place of Priamo.
    """
    ctx = _context(TaxSector.TERZIARIO, WorkerCategory.IMPIEGATO)
    ccnl = ctx.contract.ccnl
    provenance = ccnl.parameters.health_funds[0].provenance
    fund = ContractualFund.model_validate({
        "code": "test_fund",
        "description": "Compulsory fund",
        "on_statement": True,
        "in_place_of": "PRIAMO",
        "provenance": provenance,
        **rules,
    })
    parameters = ccnl.parameters.model_copy(update={"health_funds": (fund,)})
    cast("SimpleNamespace", ctx.contract).ccnl = ccnl.model_copy(
        update={"parameters": parameters}
    )
    return ctx


def test_covered_level_loses_the_firm_share() -> None:
    """A fund restricted to level 3 covers a worker at level 3."""
    ctx = _with_fund(levels=frozenset({"3"}))

    assert _rate(ctx) == Decimal(0)


def test_fixed_term_coverage_uses_the_competence_year() -> None:
    """January through March 2026 meets a three-month yearly minimum."""
    ctx = _with_fund(minimum_fixed_term_months=3, fixed_term_months_in_year=True)
    request = cast("SimpleNamespace", ctx.request)
    request.contract_type = FixedTerm()
    request.employment_period = EmploymentPeriod(date(2025, 12, 1), date(2026, 3, 31))

    assert _rate(ctx) == Decimal(0)


def test_the_others_keep_the_share() -> None:
    """An operaio, and the staff of an industrial firm."""
    operaio = _context(TaxSector.TERZIARIO, WorkerCategory.OPERAIO)
    industry = _context(TaxSector.INDUSTRIA, WorkerCategory.IMPIEGATO)

    assert _rate(operaio) == Decimal("0.01")
    assert _rate(industry) == Decimal("0.01")
