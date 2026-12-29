"""Signed base Art. 3 cc. 2-4 (PDF pp. 24-25), Art. 54 (pp. 84-85).

Level F in January 2026: minimum EUR 2,021.12. Dismissed in probation on
10 January after the first service month, a group 1 worker receives half of
that month, EUR 1,010.56; resignation pays 7/22 of it, EUR 643.08. The
company also owes half the EUR 37 monthly result-premium substitute, EUR
18.50, where no company premium is declared. A dismissal for just cause
has no notice indemnity, not even though the TFR remains due.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import TerminationCause
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")

_CCNL = "gomma-plastica-federazione-gomma-plastica"


def _base(result: PeriodResult) -> Decimal:
    return next(
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary")
    )


def test_first_group_probation_dismissal_pays_until_half_month() -> None:
    """Art. 3 c. 3: F employee, dismissed after the first service month."""
    worker = Leaver(_CCNL, "F", date(2025, 12, 1), category=WorkerCategory.IMPIEGATO)
    probation = date(2026, 1, 31)
    dismissed = terminate(worker, date(2026, 1, 10), probation_until=probation)
    resigned = terminate(
        worker,
        date(2026, 1, 10),
        TerminationCause.RESIGNATION,
        probation_until=probation,
    )
    operative = terminate(
        Leaver(_CCNL, "F", date(2025, 12, 1), category=WorkerCategory.OPERAIO),
        date(2026, 1, 10),
        probation_until=probation,
    )
    assert _base(dismissed) == Decimal("1010.56")
    assert _base(resigned) == _base(operative) == Decimal("643.08")
    assert decision(dismissed, "notice_not_owed_in_probation").amount == 0
    assert next(
        i.amount
        for i in dismissed.pay_items
        if i.item_id.startswith("allowance_GP_PDR_SOSTITUTIVO")
    ) == Decimal("18.50")


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        pytest.param(date(2025, 11, 14), "748.32", id="second-month"),
        pytest.param(date(2025, 11, 1), "1175.93", id="third-month"),
    ],
)
def test_level_a_probation_dismissal_around_the_second_month(
    hired: date, paid: str
) -> None:
    """Art. 3 c. 3: two months of service pay for levels A and Q, then the half."""
    worker = Leaver(_CCNL, "A", hired, category=WorkerCategory.IMPIEGATO)
    result = terminate(worker, date(2026, 1, 10), probation_until=date(2026, 4, 30))
    assert _base(result) == Decimal(paid)


def test_just_cause_dismissal_owes_no_notice() -> None:
    """Art. 54, PDF pp. 84-85: immediate end loses notice, not TFR."""
    worker = Leaver(_CCNL, "I", date(2025, 12, 1), category=WorkerCategory.OPERAIO)
    result = terminate(worker, date(2026, 6, 30), just_cause=True)
    assert decision(result, "notice_not_owed").amount == 0
    assert any(i.item_id.startswith("tfr_") and i.amount > 0 for i in result.pay_items)
