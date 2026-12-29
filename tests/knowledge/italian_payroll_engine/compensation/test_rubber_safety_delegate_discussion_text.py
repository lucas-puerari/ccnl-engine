"""Hand-worked Art. 41 safety discussion pay, signed base PDF p. 72."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
run = partial(
    _run,
    1,
    ccnl="gomma-plastica-federazione-gomma-plastica",
    level="I",
    hired=date(2026, 1, 1),
    company_premium=True,
)


def test_approved_safety_delegate_discussion_preserves_actual_pay() -> None:
    """Employer designates an exposed-group delegate for an on-shift meeting.

    At level I the January 2026 minimum is EUR 1,614.73. A stated
    EUR 20 individual merit element makes actual monthly pay EUR 1,634.73.
    The meeting is recorded as working time, not unpaid absence or extra pay.
    """
    ordinary = run()
    meeting = run(elements=(IndividualElement("merit", Decimal(20)),))
    assert ordinary.period_gross == Decimal("1614.73")
    assert meeting.period_gross == Decimal("1634.73")
    assert meeting.period_gross - ordinary.period_gross == Decimal("20.00")
