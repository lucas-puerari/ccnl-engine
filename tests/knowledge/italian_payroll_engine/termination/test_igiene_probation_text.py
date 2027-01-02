"""Servizi ambientali, art. 5 cc. 9-12 (pp. 18-19): an exit in probation.

- C. 10: a resignation pays the days worked.
- C. 11: a dismissal pays "la retribuzione globale per metà o per intero", to the
  15th or after it.  The 50.00 of the indennita integrativa are "computabile
  unicamente" in the sickness and the injury (art. 27, p. 92): the days employed.

C1 hired in 2026, no steps: 2148.77 of base and 10.33 of EDR, half of each 1074.39
and 5.17.  The days are the twenty-sixths from Monday to Saturday.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.igiene_cases import payslip, worker

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")

_DISMISSAL = TerminationCause.DISMISSAL
_RESIGNATION = TerminationCause.RESIGNATION


@pytest.mark.parametrize(
    ("hired", "ended", "cause", "amount"),
    [
        # 1074.39 + 5.17 + 50 x 7/26
        (date(2026, 8, 1), date(2026, 9, 8), _DISMISSAL, "1093.02"),
        # 578.52 + 2.78 + 13.46, seven days of 26
        (date(2026, 8, 1), date(2026, 9, 8), _RESIGNATION, "594.76"),
        # 1074.39 + 5.17 + 50 x 13/26
        (date(2026, 8, 1), date(2026, 9, 15), _DISMISSAL, "1104.56"),
        # 2148.77 + 10.33 + 50 x 14/26
        (date(2026, 8, 1), date(2026, 9, 16), _DISMISSAL, "2186.02"),
        # the half is the same in a month whose first 15 days hold 12 working ones
        # 1074.39 + 5.17 + 50 x 8/26
        (date(2026, 1, 12), date(2026, 2, 10), _DISMISSAL, "1094.94"),
        # hired on the 7th: 1074.39 + 5.17 + 50 x 3/26
        (date(2026, 9, 7), date(2026, 9, 9), _DISMISSAL, "1085.33"),
    ],
    ids=[
        "dismissed_on_the_8th",
        "resigned_on_the_8th",
        "dismissed_on_the_15th",
        "dismissed_on_the_16th",
        "in_february",
        "hired_in_the_month",
    ],
)
def test_the_pay_of_the_last_month(
    hired: date, ended: date, cause: TerminationCause, amount: str
) -> None:
    """P. 19 cc. 10-11: half or whole for a dismissal, the days for the rest."""
    period = EmploymentPeriod(
        hired, ended_on=ended, ended_by=cause, probation_until=date(2026, 12, 31)
    )
    result = payslip(ended.month, worker(hired=hired, employment_period=period))
    monthly = {"base_salary", "allowance", "EDR", "INDEMN_INT"}
    lines = {
        i.item_id: i.amount
        for i in result.pay_items
        if any(i.item_id.startswith(name) for name in monthly)
    }
    assert sum(lines.values()) == Decimal(amount), lines
