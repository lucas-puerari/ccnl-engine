"""Logistica art. 6, the steps of the riders (p. 26), on the tables of p. 82.

"Lettera I: [...] parametro 110 che trascorsi 6 mesi passerà al parametro
116; Lettera L: [...] parametro 110 che trascorsi 6 mesi passerà al parametro
116 e trascorsi ulteriori 9 mesi passerà al parametro 119."

A rider hired on 1 January 2026 at parametro 110.  June is the sixth month
on 110, July the first on 116.  The L rider spends nine more months on 116,
July 2026 to March 2027, and is paid 119 from April 2027.  Minimo plus the
allowance EPA,
p. 82: 2026 I 1.639,65 / 1.728,52, L 1.646,32 / 1.735,19 / 1.779,65; 1.1.2027
I 1.738,52 (116), L 1.751,86 (116) and 1.796,32 (119).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("logistica-trasporto-confetra-viaggiante")

_CCNL = "logistica-trasporto-confetra-viaggiante"
_HIRED = date(2026, 1, 1)


def _base(level: str, year: int, month: int, started: date | None = _HIRED) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                roles=frozenset(),
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                level_started_on=started,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id.startswith(("base_", "allowance_EPA_"))
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("level", "year", "month", "expected"),
    [
        ("I110", 2026, 6, "1639.65"),
        ("I110", 2026, 7, "1728.52"),
        ("I110", 2027, 4, "1738.52"),
        ("L110", 2026, 6, "1646.32"),
        ("L110", 2026, 7, "1735.19"),
        ("L110", 2027, 3, "1751.86"),
        ("L110", 2027, 4, "1796.32"),
    ],
    ids=[
        "bicycle-sixth-month",
        "bicycle-seventh-month",
        "bicycle-stays-at-116",
        "moped-sixth-month",
        "moped-seventh-month",
        "moped-ninth-month-on-116",
        "moped-tenth-month-on-116",
    ],
)
def test_the_rider_steps_up_from_the_hire(
    level: str, year: int, month: int, expected: str
) -> None:
    """Stated at 110 from the hire, the rider is paid the step reached."""
    assert _base(level, year, month) == Decimal(expected)


def test_a_rider_stated_at_116_counts_nine_months_on_it() -> None:
    """At 116 since 1 July 2026: March 2027 still 116, April 2027 119."""
    started = date(2026, 7, 1)
    assert _base("L116", 2027, 3, started) == Decimal("1751.86")
    assert _base("L116", 2027, 4, started) == Decimal("1796.32")


def test_the_entry_step_starts_on_the_hire() -> None:
    """A rider hired at 110 needs no level start: it is the hire date."""
    assert _base("L110", 2026, 6, None) == Decimal("1646.32")
    assert _base("L110", 2026, 7, None) == Decimal("1735.19")
    assert _base("L110", 2027, 4, None) == Decimal("1796.32")
