"""Logistica, Sezione quarta - Artigiana, art. 1: the FSBA.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 1 point 9 (p. 104): "pari allo 0,45% a carico dei datori di lavoro.
  Tale percentuale è incrementata dello 0,15% della retribuzione imponibile
  previdenziale, a carico dei lavoratori"; the table of the agreement of 17
  December 2021 (p. 107) prints the same shares;
- Regolamento FSBA of 11 September 2024 (PDF c345db470ee7), art. 3 c. 1:
  above 15 employees "0,60% + 0,40%", 1/4 to the worker and 3/4 to the
  employer: 0.75% and 0.25%.

The worker hired in 2015 has 5 increments of 24.79.  At 3rd Super 1970.37 +
30.00 (EPA) + 123.95 + 10.00 (EDR of 2021) = 2134.32, at C3 1971.61 + 50.00 +
123.95 + 10.04 = 2155.60; the INPS base is the euro.  On 2134: 0.45% is 9.60,
0.15% 3.20, 0.75% 16.01 (16.005), 0.25% 5.34 (5.335).  On 2156: 9.70, 3.23,
16.17 and 5.39.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_BOTH = pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=["staff", "drivers"])
_LEVEL = {_STAFF: "3S", _TRAVEL: "C3"}
_HIRED = date(2015, 1, 1)
_CRAFT = TaxSector.ARTIGIANATO


def _run(
    ccnl: str,
    sector: TaxSector | None,
    *,
    subsector: str | None = "artigianato",
    headcount: int = 15,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 26),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=_LEVEL[ccnl],
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(headcount),
                inps_sector=sector,
                subsector=subsector,
                contractual_funds=frozenset({"ebna", "sanarti", "ebilog"}),
            ),
        )
    )


def _fsba(result: PeriodResult) -> tuple[Decimal, Decimal] | None:
    found = {c.name: c.amount for c in result.contribution_breakdown.components}
    if "solidarity_fund_employer" not in found:
        return None
    return found["solidarity_fund_employer"], found["solidarity_fund_employee"]


def _unstated(result: PeriodResult) -> list[bool]:
    return [i.blocks for i in result.issues if i.code == "fund_subsector_unknown"]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_staff_of_an_artisan_firm() -> None:
    """9.60 and 3.20 up to 15 employees, 16.01 and 5.34 above."""
    small, large = (_fsba(_run(_STAFF, _CRAFT, headcount=n)) for n in (15, 16))

    assert small == (Decimal("9.60"), Decimal("3.20"))
    assert large == (Decimal("16.01"), Decimal("5.34"))


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_drivers_of_an_artisan_firm() -> None:
    """9.70 and 3.23 up to 15 employees, 16.17 and 5.39 above."""
    small, large = (_fsba(_run(_TRAVEL, _CRAFT, headcount=n)) for n in (15, 16))

    assert small == (Decimal("9.70"), Decimal("3.23"))
    assert large == (Decimal("16.17"), Decimal("5.39"))


@_BOTH
@pytest.mark.parametrize("sector", [TaxSector.INDUSTRIA, TaxSector.TERZIARIO])
def test_the_firms_of_the_other_sectors_owe_none(ccnl: str, sector: TaxSector) -> None:
    """Art. 1 of the Regolamento binds the firms of the artigianato alone."""
    result = _run(ccnl, sector, subsector=None)

    assert _fsba(result) is None
    assert _unstated(result) == []


@_BOTH
def test_a_craft_firm_without_its_sub_sector_is_a_missing_fact(ccnl: str) -> None:
    """Charged Sanilog and Ebilog, not EBNA and SAN.ARTI.: the run is blocked."""
    result = _run(ccnl, _CRAFT, subsector=None)
    items = {i.item_id.split("_", maxsplit=1)[0] for i in result.pay_items}

    assert _unstated(result) == [True]
    assert "sanilog" in items
    assert "sanarti" not in items
    assert _unstated(_run(ccnl, _CRAFT)) == []
    assert _unstated(_run(ccnl, None, subsector=None)) == []
