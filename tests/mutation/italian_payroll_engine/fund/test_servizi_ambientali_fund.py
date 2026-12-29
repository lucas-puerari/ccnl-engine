"""Hand oracle: the INPS rates of the Igiene ambientale employers.

The collection of waste is industria (c.s.c. 1.16.01), the treatment and
disposal terziario (c.s.c. 7.07.08: INPS circ. 86/2021 annex 2).  Both are
in the Fondo di solidarietà dei servizi ambientali, outside CIGO, CIGS and
FIS: 0.45% up to 15 employees, 0.65% above, two thirds employer (circ.
85/2024 p. 7, circ. 86/2021 pp. 12-13), and 10 EUR a month for each
permanent worker out of the probation (D.I. 103594/2019 art. 9 c. 4).

Industria, operaio: IVS 23.81, CUAF 0.68, NASpI 1.61, Fondo garanzia 0.20,
maternità 0.46, malattia 2.22 = 28.98, the impiegato 26.76 (no sickness).
Terziario: maternità 0.24, malattia 2.44 for both = 28.98.  Plus the fund,
0.30 employer and 0.15 worker up to 15, 0.43333 and 0.21667 above.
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
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 1, 1)
_FIXED = "solidarity_fund_fixed"


def _run(
    headcount: int = 10,
    sector: TaxSector | None = TaxSector.INDUSTRIA,
    category: WorkerCategory = WorkerCategory.OPERAIO,
    contract: Permanent | FixedTerm | None = None,
    probation_until: date | None = None,
    run: PayrollRun | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="igiene-ambientale-utilitalia",
                level_code="C1",
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED, None, probation_until=probation_until
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                category=category,
            ),
            employer=EmployerProfile(
                headcount=Headcount(headcount), inps_sector=sector
            ),
        )
    )


def _rates(result: PeriodResult) -> dict[str, Decimal]:
    return {c.name: c.rate for c in result.contribution_breakdown.components}


def _fixed(result: PeriodResult) -> Decimal:
    return sum(
        (
            c.amount
            for c in result.contribution_breakdown.components
            if c.name == _FIXED
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("headcount", "employer", "employee"),
    [
        (10, "0.0030", "0.0015"),
        (30, "0.0043333", "0.0021667"),
        (60, "0.0043333", "0.0021667"),
    ],
)
@pytest.mark.parametrize(
    ("sector", "category", "rates"),
    [
        (TaxSector.INDUSTRIA, WorkerCategory.OPERAIO, "0.2898"),
        (TaxSector.INDUSTRIA, WorkerCategory.IMPIEGATO, "0.2676"),
        (TaxSector.TERZIARIO, WorkerCategory.OPERAIO, "0.2898"),
        (TaxSector.TERZIARIO, WorkerCategory.IMPIEGATO, "0.2898"),
    ],
)
def test_the_fund_replaces_the_wage_integration_shares(
    headcount: int,
    employer: str,
    employee: str,
    sector: TaxSector,
    category: WorkerCategory,
    rates: str,
) -> None:
    """The sector rates without CIGO, CIGS and FIS, with the tier of the fund."""
    found = _rates(_run(headcount, sector, category))
    assert found["ivs_employee"] == Decimal("0.0919")
    assert found["non_ivs_employee"] == Decimal(employee)
    assert found["ivs_employer"] + found["non_ivs_employer"] == Decimal(
        rates
    ) + Decimal(employer)


def test_ten_euro_for_a_permanent_worker_out_of_the_probation() -> None:
    """10 EUR on the employer, on top of the rates."""
    result = _run()
    assert _fixed(result) == Decimal("10.00")


@pytest.mark.parametrize(
    ("probation_until", "fixed"),
    [
        (date(2026, 6, 30), "0"),
        (date(2026, 6, 29), "10.00"),
        (date(2026, 5, 31), "10.00"),
    ],
    ids=["in_probation_at_month_end", "out_on_the_last_day", "out_before"],
)
def test_the_probation_on_the_last_day_of_the_month(
    probation_until: date, fixed: str
) -> None:
    """Owed when the worker is out of the probation on the last day."""
    assert _fixed(_run(probation_until=probation_until)) == Decimal(fixed)


def test_nothing_for_a_fixed_term_worker() -> None:
    """Art. 9 c. 4 names the permanent workers only."""
    term = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)
    assert _fixed(_run(contract=term)) == 0


def test_nothing_for_an_executive() -> None:
    """The dirigenti are outside the fund."""
    assert _fixed(_run(category=WorkerCategory.DIRIGENTE)) == 0


def test_twelve_payments_not_the_extra_months() -> None:
    """The fourteenth pays no fixed amount."""
    run = PayrollRun.fourteenth(2026, 6)
    assert _fixed(_run(run=run)) == 0


def test_an_unstated_sector_reads_the_industria_with_a_notice() -> None:
    """The collection of waste is the core activity: no blocker."""
    result = _run(sector=None)
    (notice,) = [i for i in result.notices if i.code == "inps_sector_unknown"]
    assert "industria" in notice.message
    assert not any("inps_sector" in b.detail for b in result.blockers)
    assert _rates(result) == _rates(_run())
