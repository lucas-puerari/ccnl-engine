"""The runs of Logistica by the sub-sector of the employer."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.calendar.tax_year.rules import DEFAULT_PAYMENT_DAY
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.run.models import PayrollRun

STAFF = "logistica-trasporto-confetra"
DRIVERS = "logistica-trasporto-confetra-viaggiante"
HIRED = date(2025, 1, 2)

_ENGINE = PayrollEngine.bundled()


def employment(ccnl: str, hired: date = HIRED, ended: date | None = None) -> Employment:
    """Return an operaio of level 3 of the staff, or C3 of the drivers.

    Returns:
        The permanent employment.
    """
    return Employment(
        ccnl_id=ccnl,
        level_code="3" if ccnl == STAFF else "C3",
        category=WorkerCategory.OPERAIO,
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired, ended),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        roles=frozenset(),
        tfr_treasury_fund=False,
    )


def employer(subsector: str | None) -> EmployerProfile:
    """Return an employer of 8 of ``subsector``.

    Returns:
        The employer profile.
    """
    return EmployerProfile(
        headcount=Headcount(8), legacy_section_applicable=False, subsector=subsector
    )


def calculate(
    worker: Employment,
    subsector: str | None,
    run: PayrollRun,
    *events: WorkEvent,
    state: PeriodState | None = None,
) -> PeriodResult:
    """Return the run of ``worker``, on ``state`` or a tax year just opened.

    Returns:
        The result.
    """
    return _ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, DEFAULT_PAYMENT_DAY),
            employment=worker,
            employer=employer(subsector),
            facts=PeriodFacts(events=events),
            opening_state=state or fresh_tax_year(run.year),
        )
    )


def ratei(result: PeriodResult) -> dict[str, Decimal]:
    """Return the ratei ``result`` pays.

    Returns:
        The amounts by the name of the extra month.
    """
    return {
        item.item_id.split("_")[2]: item.amount
        for item in result.pay_items
        if item.item_id.startswith("extra_month_")
    }
