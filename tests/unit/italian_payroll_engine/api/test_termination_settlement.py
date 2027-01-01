"""Ratei at the termination on runs computed on their own: what blocks them.

CCNL Terziario Confcommercio, Testo Unico 30 July 2019
(https://www.ebinter.it/ebinter-site/wp-content/uploads/2022/01/
CCNL-Terziario-Distribuzione-e-Servizi_30-Luglio-2019.pdf), art. 220: the
tredicesima counts the months of the calendar year, art. 221: the
quattordicesima the twelve months before 1 July.  A run computed on its own
does not know what an earlier extra-month run of the window paid, nor, on
an imported history, the absences of the earlier months that suspend the
accrual: it names both instead of settling them.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.extra_month.liquidation.services import _window_months


@pytest.mark.parametrize(
    ("payment_month", "ended_month", "months"),
    [
        (6, 11, range(7, 12)),
        (11, 11, range(1, 12)),
        (12, 11, range(1, 12)),
        (12, 1, range(1, 2)),
    ],
)
def test_the_window_runs_from_the_month_after_the_payment_to_the_leaving(
    payment_month: int, ended_month: int, months: range
) -> None:
    """A payment before the leaving month opens the window the month after it."""
    assert _window_months(payment_month, ended_month) == months
