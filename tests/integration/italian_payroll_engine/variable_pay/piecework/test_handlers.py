"""The piecework handler: what it posts, records and notices.

Federmeccanica C3 on a minimo of 1,730 and a divisor of 173 is 10.00 an hour,
and its least profit is 0.97% of it: 9.70 for 100 hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import PieceworkEvent
from tests.knowledge.italian_payroll_engine.confapi_cases import run


@pytest.mark.census("metalmeccanico-confapi")
def test_the_notice_of_the_other_table() -> None:
    """Confapi level 5: 1.50% in the goldsmiths' firms, the roles not stated."""
    result = run(9, PieceworkEvent(date(2026, 9, 30), Decimal(10), Decimal(5)))
    (issue,) = [i for i in result.issues if i.code == "piecework_other_minimum"]

    assert issue.capability == "piecework"
    assert issue.message == (
        "the CCNL sets the minimum profit of the role 'oreficeria' at 1.50% of the "
        "minimo, and the amounts shown do not: state it in Employment.roles if it "
        "is the case, or an empty set if not"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.blocks is False
