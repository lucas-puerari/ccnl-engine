"""The imported ratei of an extra month checked against the employment.

A previous provider can only have matured a rateo for a month of the
employment it counted: six ratei to 31 March for a worker hired in January
would pay three months that never were.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow

__all__ = ["imported_window_errors"]


def imported_window_errors(
    windows: tuple[ExtraMonthWindow, ...], employment: EmploymentPeriod | None
) -> tuple[str, ...]:
    """Return why imported windows do not fit the employment.

    Args:
        windows: The extra-month windows of the opening state; only those
            whose days are not known (imported) are checked.
        employment: The employment period, ``None`` when not tracked.

    Returns:
        One reason per window that holds more ratei than the months of the
        employment up to its ``through`` (each month touched counts whole,
        the most a rateo can be), or that counts days before the hire.
    """
    if employment is None:
        return ()
    hired = employment.started_on
    errors = []
    for window in windows:
        if window.days_known or not window.matured:
            continue
        if window.through < hired:
            errors.append(
                f"{window.kind.value} {window.payment_year}: {window.matured} ratei "
                f"through {window.through}, before the hire on {hired}"
            )
            continue
        months = (
            (window.through.year - hired.year) * 12
            + (window.through.month - hired.month)
            + 1
        )
        if window.matured > months:
            errors.append(
                f"{window.kind.value} {window.payment_year}: {window.matured} ratei "
                f"through {window.through}, more than the {months} month(s) of "
                f"the employment from {hired}"
            )
    return tuple(errors)
