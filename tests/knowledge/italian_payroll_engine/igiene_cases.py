"""One worker of the Servizi ambientali CCNL and the items of a month."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from italian_payroll_engine import EmployerProfile, Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

CCNL = "igiene-ambientale-utilitalia"
HIRED_2014 = date(2014, 1, 1)


def worker(
    level: str = "C1",
    hired: date = HIRED_2014,
    **facts: Any,  # noqa: ANN401
) -> Employment:
    """Return a permanent worker of ``level``, in service since ``hired``.

    Returns:
        The employment, with ``facts`` in place of its defaults.
    """
    plain = Employment(
        ccnl_id=CCNL,
        level_code=level,
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset(),
        pension_fund=NoPensionFund(),
        tfr_fund=no_tfr_fund(),
        tfr_treasury_fund=False,
        una_tantum_reduced_months=Decimal(0),
    )
    return replace(plain, **facts)


def payslip(
    month: int,
    employment: Employment | None = None,
    *events: WorkEvent,
    employer: EmployerProfile = EMPLOYER,
) -> PeriodResult:
    """Calculate the regular run of a month of 2026.

    Returns:
        The payslip of ``employment``, a C1 hired in 2014 by default.
    """
    return regular_period(
        employment=employment or worker(),
        month=month,
        events=events,
        employer=employer,
    )


def items(result: PeriodResult) -> dict[str, Decimal]:
    """Read the pay items of a payslip.

    Returns:
        The amount of each item, by its id without the run.
    """
    period = result.period_id
    run = f"{period.year}-{period.month:02}-regular"
    return {
        item.item_id.replace(run, "").strip("_"): item.amount
        for item in result.pay_items
    }
