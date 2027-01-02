"""Local salary tranches at exit: Art. 57(2), p. 81 and Art. 36(2), p. 48."""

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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    PublicEndOfService,
    TerminationCause,
)

pytestmark = pytest.mark.census("funzioni-locali-aran")
_D = Decimal


@pytest.mark.parametrize(
    ("year", "salary", "thirteenth", "base", "tfs", "tfr"),
    [
        (2026, "2019.63", "497.99", "2014.10", "72.51", "122.86"),
        (2027, "2055.86", "506.92", "2050.22", "73.81", "125.06"),
    ],
    ids=["2026", "2027"],
)
@pytest.mark.parametrize(
    "regime", [PublicEndOfService.TFR_INPS, PublicEndOfService.TFS], ids=["tfr", "tfs"]
)
def test_only_tranches_in_force_feed_the_end_of_service_base(
    year: int,
    salary: str,
    thirteenth: str,
    base: str,
    tfs: str,
    tfr: str,
    regime: PublicEndOfService,
) -> None:
    """INADEL is on 80% of the tabellare and of its 90/365 thirteenth.

    The compartment allowance is out: "non è utile ai fini della
    determinazione della base di calcolo dell'indennità di fine servizio"
    (CCNL 22 January 2004 Art. 33(3), p. 19), nor is it in the TFR list of
    the CCNL 14 September 2000 (Art. 49, pp. 58-59). 2026: (2,019.63 +
    497.99) x .8 = 2,014.10; 2027: (2,055.86 + 506.92) x .8 = 2,050.22.
    """
    is_tfs = regime is PublicEndOfService.TFS
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 3),
            payment_date=date(year, 3, 31),
            employment=Employment(
                ccnl_id="funzioni-locali-aran",
                level_code="ISTRUTTORI",
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
                employment_period=EmploymentPeriod(
                    date(2000, 1, 1), date(year, 3, 31), TerminationCause.RESIGNATION
                ),
                public_end_of_service=regime,
            ),
            employer=EmployerProfile(Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    assert [i.amount for i in result.pay_items if i.kind == "base_salary_earning"] == [
        _D(salary)
    ]
    assert [i.amount for i in result.pay_items if i.kind == "extra_month_earning"] == [
        _D(thirteenth)
    ]
    name = "tfs_employer" if is_tfs else "tfr_employer"
    (component,) = [
        c for c in result.contribution_breakdown.components if c.name == name
    ]
    assert (component.base, component.amount) == (_D(base), _D(tfs if is_tfs else tfr))
    assert result.progressives.tfr_accrued == 0
