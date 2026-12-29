"""Runs of a worker who joins a pension fund."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import Employment, PayrollRun, PeriodInput
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributionHistory,
    EmploymentPeriod,
    PensionFundEnrolment,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import (
    EMPLOYER,
    ENGINE,
    regular_period,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

__all__ = ["HIRED", "member_run", "posted", "shares"]

#: Hiring of the worker, unless the scenario states another.
HIRED = date(2026, 1, 1)


def member_run(
    ccnl_id: str,
    level_code: str,
    fund: tuple[str, str],
    month: int,
    enrolled_on: date | None,
    *,
    apprentice: bool = False,
    hired: date = HIRED,
    young_member: bool | None = None,
    year: int = 2026,
    thirteenth: bool = False,
    category: WorkerCategory | None = None,
    first_insured: date | None = None,
) -> PeriodResult:
    """Return the regular run of ``month`` of a member of ``fund``.

    ``fund`` is the code and the worker's rate; the TFR goes to the fund.
    ``first_insured`` is the first contribution to a mandatory scheme.
    ``thirteenth`` asks for the run of the thirteenth paid in the month.

    Returns:
        The result of the run.
    """
    code, rate = fund
    member = Employment(
        ccnl_id=ccnl_id,
        level_code=level_code,
        category=category,
        seniority=new_hire(),
        contract_type=Apprentice(0) if apprentice else Permanent(),
        employment_period=EmploymentPeriod(hired),
        contribution_history=None
        if first_insured is None
        else ContributionHistory(first_insured),
        pension_fund=PensionFundEnrolment(
            code,
            Decimal(rate),
            tfr_to_fund=True,
            enrolled_on=enrolled_on,
            young_member=young_member,
        ),
    )
    if not thirteenth:
        return regular_period(year=year, month=month, employment=member)
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.thirteenth(year, month),
            payment_date=date(year, month, 16),
            employment=member,
            employer=EMPLOYER,
        )
    )


def posted(result: PeriodResult) -> tuple[Decimal, ...]:
    """Return the contributions of the run.

    Returns:
        The employer share, the worker share and the solidarity, zero when
        not posted.
    """
    run_id = result.run.run_id if result.run is not None else ""
    items = {i.item_id: i.amount for i in result.pay_items}
    names = ("pension_fund_employer", "pension_fund_employee", "pension_solidarity")
    return tuple(items.get(f"{name}_{run_id}", Decimal(0)) for name in names)


def shares(*amounts: str) -> tuple[Decimal, ...]:
    """Return expected contributions.

    Returns:
        ``amounts`` as decimals, in the order of :func:`posted`.
    """
    return tuple(Decimal(a) for a in amounts)
