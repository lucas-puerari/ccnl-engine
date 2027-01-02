"""Utilitalia, arts. 15 and 27: the general monthly minima at each change.

Consolidated text pp. 69-71 (classification), 94 (renewal), 96-97
("TABELLA ECONOMICA NUOVI PARAMETRI E CONFLUENZE"). The rows of p. 97
continue the order on p. 96. These figures are the tabular base only.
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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_AGREEMENT = "igiene-ambientale-utilitalia"
_ORDER = (
    "Q",
    "A1",
    "A2s",
    "A2",
    "B1s",
    "B1",
    "B2s",
    "B2",
    "C1s",
    "C1",
    "C2s",
    "C2",
    "D1s",
    "D1",
    "D2s",
    "D2",
)
_TABLES = {
    "2026-01-01": "3526.29 3137.93 2827.28 2688.56 2557.91 2440.06 2319.53 2220.95 "
    "2124.51 2059.93 1994.19 1901.13 1893.61 1703.52 1533.16 1355.01",
    "2026-02-01": "3518.41 3198.56 2949.21 2804.50 2668.22 2545.29 2419.56 2316.73 "
    "2216.13 2148.77 2080.19 2007.10 1999.10 1807.21 1631.26 1439.36",
    "2026-10-01": "3518.41 3198.56 2949.21 2804.50 2668.22 2545.29 2419.56 2316.73 "
    "2216.13 2148.77 2080.19 2031.09 2027.89 1839.19 1663.25 1439.36",
    "2027-01-01": "3579.30 3253.91 3000.25 2853.04 2714.40 2589.34 2461.43 2356.82 "
    "2254.48 2185.96 2116.19 2066.24 2062.98 1871.02 1692.03 1464.27",
    "2027-08-01": "3646.96 3315.42 3056.96 2906.97 2765.71 2638.28 2507.96 2401.37 "
    "2297.09 2227.28 2156.19 2105.30 2101.97 1906.39 1724.01 1491.95",
    "2027-12-01": "3714.62 3376.93 3113.67 2960.90 2817.02 2687.22 2554.49 2445.92 "
    "2339.70 2268.60 2196.19 2144.36 2140.96 1941.76 1755.99 1519.63",
}


def _month(level: str, day: date, hired: date) -> PeriodResult:
    """Run the ordinary full-time month with the stated hire date.

    Returns:
        The payroll result for the specified month.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(day.year, day.month),
            payment_date=day.replace(day=27),
            employment=Employment(
                ccnl_id=_AGREEMENT,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(100)),
        )
    )


@pytest.mark.census("igiene-ambientale-utilitalia")
@pytest.mark.parametrize("effective", _TABLES)
def test_general_monthly_minima(effective: str) -> None:
    """Assert every printed amount, including the October-only changes."""
    day = date.fromisoformat(effective)
    expected = dict(zip(_ORDER, map(Decimal, _TABLES[effective].split()), strict=True))
    assert {
        level.code
        for level in load_ccnl(_AGREEMENT).levels
        if level.valid_until is None or day < level.valid_until
    } == expected.keys() | ({"J"} if day == date(2026, 1, 1) else set())
    for code, amount in expected.items():
        month = _month(code, day, date(2025, 7, 1))
        assert [
            item.amount
            for item in month.pay_items
            if item.kind == "base_salary_earning"
        ] == [amount], code


@pytest.mark.census("igiene-ambientale-utilitalia")
def test_legacy_j_merges_in_february() -> None:
    """Art. 27 p. 96: J 1,226.54, not the 1B rate of 1,355.01.

    Art. 15 D p. 69: J flows into D2 from 1 February; p. 96 gives 1,439.36.
    January gross with Art. 27 c. 4 p. 91 allowances is 1,226.54 + 10.33 + 50.
    """
    hired = date(2025, 7, 1)
    january = _month("J", date(2026, 1, 1), hired)
    february = _month("D2", date(2026, 2, 1), hired)
    assert january.period_gross == Decimal("1286.87")
    for result, amount in ((january, "1226.54"), (february, "1439.36")):
        assert [
            item.amount
            for item in result.pay_items
            if item.kind == "base_salary_earning"
        ] == [Decimal(amount)]


@pytest.mark.census("igiene-ambientale-utilitalia")
def test_c2s_renewal_increases() -> None:
    """The former 3A earns 1994.19 + 86 + 36 + 40 + 40 = 2196.19."""
    level = next(level for level in load_ccnl(_AGREEMENT).levels if level.code == "C2s")
    before = Decimal("1994.19")
    for effective, increase in (
        ("2026-02-01", "86"),
        ("2027-01-01", "36"),
        ("2027-08-01", "40"),
        ("2027-12-01", "40"),
    ):
        before += Decimal(increase)
        assert level.base_salary.value_at(date.fromisoformat(effective)) == before
