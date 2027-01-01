"""A day past the paid days of a fixed-term contract pays nothing."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.pay.segment.rules import _segment_pay
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.types import present


def test_no_share_no_top_up_and_no_waiting_pay() -> None:
    """D.L. 463/1983 art. 5."""
    day = date(2026, 3, 9)
    segment = SickDaySegment(
        day, day, 4, SickDayKind.FIXED_TERM_LIMIT, Decimal("0.5"), Decimal(1)
    )
    work = present(load_ccnl("commercio-confcommercio").work_rules)
    rules = SickPayRules(
        load_sick_pay_rates(), True, present(work.sickness_rules), fixed_term=True
    )

    paid = _segment_pay(
        segment, Decimal(100), (rules, SicknessTerms(rules=rules)), excluded=False
    )

    assert paid == (Decimal(0), Decimal(0), Decimal(0))
