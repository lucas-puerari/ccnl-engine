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
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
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


def test_the_others_keep_the_share() -> None:
    """An operaio, and the staff of an industrial firm."""
    operaio = _context(TaxSector.TERZIARIO, WorkerCategory.OPERAIO)
    industry = _context(TaxSector.INDUSTRIA, WorkerCategory.IMPIEGATO)

    assert _rate(operaio) == Decimal("0.01")
    assert _rate(industry) == Decimal("0.01")
