"""The dated Funzioni Centrali tabellare is carried into extra pay and TFR."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    Employment,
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
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-centrali-aran")


def _run(run: PayrollRun, payment_date: date) -> PeriodResult:
    """Use a permanent Assistenti worker in the INPS-administered TFR regime.

    Returns:
        The payslip for the given run.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=payment_date,
            employer=EMPLOYER,
            employment=Employment(
                ccnl_id="funzioni-centrali-aran",
                level_code="ASSISTENTI",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2020, 1, 1)),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                public_end_of_service=PublicEndOfService.TFR_INPS,
            ),
            facts=PeriodFacts(),
        )
    )


@pytest.mark.parametrize(("year", "monthly"), [(2026, "1834.56"), (2027, "1873.56")])
def test_renewal_table_flows_into_the_thirteenth(year: int, monthly: str) -> None:
    """c246097 art. 36(1) p. 54: 22014.77/12 then 22482.77/12, times 12/12."""
    result = _run(PayrollRun.thirteenth(year, 12), date(year, 12, 21))
    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary_")
    ] == [Decimal(monthly)]


@pytest.mark.parametrize(
    ("year", "monthly", "share"),
    [(2026, "1834.56", "126.77"), (2027, "1873.56", "129.46")],
)
def test_renewal_table_flows_into_public_tfr(
    year: int, monthly: str, share: str
) -> None:
    """c246097 art. 36(1-2) p. 54: only the increase effective in January is due.

    Base from Table 3 over 12; apply the existing public TFR factor of .0691.
    """
    result = _run(PayrollRun.regular(year, 1), date(year, 1, 27))
    (decision,) = [d for d in result.decisions if d.capability == "tfr"]
    assert decision.inputs["base"] == Decimal(monthly)
    assert decision.inputs["quota"] == Decimal(share)
