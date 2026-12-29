"""ABI signed arts. 2, 91, 99 and 101, PDF pp. 10, 223, 241-247.

The firm supplies the classified level_code. The payroll engine pays that grade;
it does not infer a grade from staffing or job descriptions.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)
from tests.knowledge.italian_payroll_engine.compensation.test_higher_duties_stretch_text import (  # noqa: E501
    _base,
)

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("grade", "amount"),
    [
        ("1e2A", "2479.45"),
        ("QD1", "3743.21"),
        ("QD2", "3965.48"),
        ("QD3", "4396.88"),
        ("QD4", "5160.06"),
        ("3A1", "2742.34"),
        ("3A2", "2890.41"),
        ("3A3", "3059.49"),
        ("3A4", "3341.90"),
    ],
    ids=[
        "complementary-area",
        "branch-5",
        "branch-7",
        "branch-8",
        "branch-10",
        "cashier",
        "small-branch-1",
        "small-branch-2",
        "small-branch-4",
    ],
)
def test_the_employer_classified_level_pays_its_signed_table(
    grade: str, amount: str
) -> None:
    """Arts. 2(3), 91(4), 101(4-5): grade supplied by the employer.

    Branch minima are QD1 at five, QD2 at seven, QD3 at eight, QD4
    at ten staff; small branches and cashiers use the third area.
    March 2026 amounts are those of signed renewal p. 43.
    """
    assert _run(grade, PayrollRun.regular(2026, 3)).period_gross == Decimal(amount)


def test_a_stably_assigned_higher_level_pays_the_new_grade() -> None:
    """Art. 99(6-7), pp. 241-242: >=3 hours/day for >=10 days/month.

    The employer states that the assignment is permanent through level_code
    (a whole April); 3A1 2742.34 to 3A4 3341.90 adds EUR 599.56/month.
    The engine cannot verify the assignment threshold from a level code.
    """
    assert _base(
        "bancari-abi",
        WorkerCategory.IMPIEGATO,
        "3A1",
        4,
        (MonthSegment(date(2026, 4, 1), "3A4"),),
    ) == Decimal("3341.90")
