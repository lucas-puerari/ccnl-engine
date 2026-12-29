"""Whether a run is the last of its tax year or of the employment."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.tax_credit.recovery.models import InstallmentRun
from italian_payroll_engine.withholding.cap.services import ends_in_year

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["installment_run", "settles_tax_year"]


def installment_run(
    kind: RunKind,
    employment_period: EmploymentPeriod | None,
    fiscal_year: int,
    *,
    takes_last_slot: bool,
) -> InstallmentRun:
    """Return the run as the credit recoveries see it.

    The run is final when it is a termination run, or when the employment
    ends in the tax year and the run takes its last withholding slot: no
    later payslip can carry an installment.

    Returns:
        Whether the run is final and whether it is an adjustment.
    """
    final = kind is RunKind.TERMINATION or (
        ends_in_year(employment_period, fiscal_year) and takes_last_slot
    )
    return InstallmentRun(final=final, adjustment=kind is RunKind.ADJUSTMENT)


def settles_tax_year(
    run: InstallmentRun, kind: RunKind, *, takes_last_slot: bool
) -> bool:
    """Return whether the run settles the tax year (the conguaglio).

    Returns:
        ``True`` when the run takes the last withholding slot of the year
        or is the last run of the employment.
    """
    return run.final or (kind.consumes_withholding_slot and takes_last_slot)
