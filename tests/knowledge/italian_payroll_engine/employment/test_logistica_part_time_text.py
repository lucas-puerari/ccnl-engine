"""Logistica art. 56, the part-time premiums (pp. 70-71, page images).

- C. 13: the hours of an elastic clause (cc. 7, 8 and 8 bis) get "la quota
  oraria della retribuzione globale maggiorata del 15%"; moved hours are
  already in the monthly pay and take the 15% alone;
- c. 16: supplementary hours "con la maggiorazione [...] del 18% della quota
  oraria della retribuzione globale", up to 30% of the agreed hours a year;
  c. 17: 40% beyond.  The article names the travelling parametri I and L
  (cc. 4, 8 bis, 12): it binds the travelling staff too.

Art. 61 c. 3: the hourly quota is the monthly pay over 168.  March 2026, 20
of 39 hours: level 3 has 1946.84 / 168 = 11.5883 an hour, C3 2021.61 / 168
= 12.0334.  Two hours:

- supplementary: 27.35 and 28.40 (118%); past the 30%: 32.45 and 33.69 (140%);
- moved: 3.48 and 3.61 (15%);
- added: 26.65 and 27.68 (115%).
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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

_HIRED = date(2025, 1, 1)
_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_LEVEL = {_STAFF: "3", _TRAVEL: "C3"}


def _two_hours(ccnl: str, kind: OvertimeKind, before: int = 0) -> Decimal:
    supplementary = kind is OvertimeKind.SUPPLEMENTARY
    event = OvertimeEvent(
        date(2026, 3, 10),
        Decimal(2),
        kind=kind,
        supplementary_hours_before=Decimal(before) if supplementary else None,
        agreed_annual_hours=Decimal(1040) if supplementary else None,
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                roles=frozenset(),
                level_code=_LEVEL[ccnl],
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(20)),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    (amount,) = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    return amount


_SUPPLEMENTARY = [
    (_STAFF, 0, "27.35"),
    (_STAFF, 312, "32.45"),
    (_TRAVEL, 0, "28.40"),
    (_TRAVEL, 312, "33.69"),
]


@pytest.mark.parametrize(
    ("ccnl", "before", "amount"),
    _SUPPLEMENTARY,
    ids=[f"{c}-{'within' if b == 0 else 'past'}-30" for c, b, _ in _SUPPLEMENTARY],
)
def test_supplementary_hours_at_18_then_40(ccnl: str, before: int, amount: str) -> None:
    """C. 16-17: 18% up to 30% of the 1040 agreed hours (312), 40% beyond."""
    assert _two_hours(ccnl, OvertimeKind.SUPPLEMENTARY, before) == Decimal(amount)


_ELASTIC = [
    (_STAFF, OvertimeKind.ELASTIC_PLACEMENT, "3.48"),
    (_STAFF, OvertimeKind.ELASTIC_INCREASE, "26.65"),
    (_TRAVEL, OvertimeKind.ELASTIC_PLACEMENT, "3.61"),
    (_TRAVEL, OvertimeKind.ELASTIC_INCREASE, "27.68"),
]


@pytest.mark.parametrize(
    ("ccnl", "kind", "amount"),
    _ELASTIC,
    ids=[f"{c}-{k.value}" for c, k, _ in _ELASTIC],
)
def test_elastic_hours_take_15(ccnl: str, kind: OvertimeKind, amount: str) -> None:
    """C. 13: moved hours the 15% alone, added hours the hour plus 15%."""
    assert _two_hours(ccnl, kind) == Decimal(amount)
