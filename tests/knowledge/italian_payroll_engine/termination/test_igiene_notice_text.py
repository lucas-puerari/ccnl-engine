"""Servizi ambientali, arts. 69 and 70: the indemnity in lieu of notice.

Consolidated text pp. 175-176; art. 27 (p. 91-92) for the retribuzione
globale, which leaves the indennità integrativa out of the indemnity; art.
30 (p. 99) for the steps, by a three-year cycle awarded on 1 January.

Art. 69 c. 3: levels J to 5 (to B2) 30 days up to ten years, 60 after;
levels 6 to Q (from B1) 90 and 180.  c. 4, employers of the CCNL of 10 July
2016: 30 to two years, 60 to five, 90 to fifteen, 120 after.  c. 5: 8 days at
the old-age pension.  Art. 70 c. 1: the retribuzione globale of those days.

By hand, January 2026, a month of notice is base and steps, 10.33 EDR, a
twelfth of the 13th (with the EDR) and of the 14th (without):

- C2, 1901.13, no step: 2229.18 for 30 days;
- C2 with three steps of 19.11, 1958.46: 4592.12 for 60 days;
- A2, 2688.56, no step: 3147.844167, 9443.53 for 90 days, 839.43 for 8;
- A2 with three steps of 26.04, 2766.68: 19433.91 for 180 days, 9716.95
  for 90;
- A2 with 24/36 of a step, 2705.92: 6336.20 for 60 days;
- A2 with 168/36 of a step (121.52), 2810.08: 13158.47 for 120 days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    DismissalGround,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_ENDED = date(2026, 1, 31)
_ORDINARY, _OLD = "ordinary_regime", "ccnl_2016_regime"


@pytest.mark.census("igiene-ambientale-utilitalia")
@pytest.mark.parametrize(
    ("regime", "level", "hire_year", "ground", "amount"),
    [
        (_ORDINARY, "C2", 2025, None, "2229.18"),
        (_ORDINARY, "C2", 2015, None, "4592.12"),
        (_ORDINARY, "A2", 2025, None, "9443.53"),
        (_ORDINARY, "A2", 2015, None, "19433.91"),
        (_OLD, "A2", 2025, None, "3147.84"),
        (_OLD, "A2", 2022, None, "6336.20"),
        (_OLD, "A2", 2015, None, "9716.95"),
        (_OLD, "A2", 2010, None, "13158.47"),
        (_ORDINARY, "A2", 2025, DismissalGround.RETIREMENT, "839.43"),
        (_OLD, "A2", 2025, DismissalGround.RETIREMENT, "839.43"),
    ],
    ids=[
        "lower-30",
        "lower-60",
        "upper-90",
        "upper-180",
        "old-30",
        "old-60",
        "old-90",
        "old-120",
        "pension",
        "pension-old",
    ],
)
def test_the_indemnity_of_each_band(
    regime: str,
    level: str,
    hire_year: int,
    ground: DismissalGround | None,
    amount: str,
) -> None:
    """Arts. 69-70: the days of the band on the global pay of January."""
    hired = date(hire_year, 1, 1)
    result = regular_period(
        employment=Employment(
            ccnl_id="igiene-ambientale-utilitalia",
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(
                hired,
                _ENDED,
                ended_by=TerminationCause.DISMISSAL,
                just_cause=False,
                dismissal_ground=ground,
            ),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        ),
        employer=EmployerProfile(headcount=Headcount(80), subsector=regime),
        payment_date=_ENDED,
        events=(NoticeIndemnityEvent(_ENDED),),
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "notice_indemnity_item"
    ] == [Decimal(amount)]
