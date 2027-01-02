"""Building crafts: the premio di fedelta and the notice of a resigning impiegato.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.
Level 5 impiegato of 2026: 1,646.04 + 522.91 + 10.33 = 2,179.28 a month, a
scatto 12.55.

- Art. 65 (p. 93): past twenty years, "una mensilita" a year at the anniversary
  of the hire.  Hired on 1 March 2006, five scatti: 2,242.03.
- Art. 72 (p. 97): the notice of a resignation is halved; the month counts
  thirteenth and fourteenth.  Level 5, eight years, four scatti, 2,229.48: half
  of two months, 2,601.06.  Level 3, under a year, 1,954.90: half a month,
  1,140.36.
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
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_ID = "edilizia-artigianato-cna"
_CLERK = WorkerCategory.IMPIEGATO


def test_the_premium_is_a_month_at_the_anniversary() -> None:
    """March, the month of the hire of twenty years before."""
    month = run(3, ccnl=_ID, level="5", category=_CLERK, hired=date(2006, 3, 1))

    premium = [i.amount for i in month.pay_items if i.kind == "loyalty_premium_earning"]
    assert premium == [Decimal("2242.03")]


def test_the_dismissal_premium_counts_the_last_day_of_service() -> None:
    """Art. 65 p. 93: March through August are six whole months of service.

    Level 5: (1,646.04 + 522.91 + 10.33 + 5 x 12.55) x 6/12 = 1,121.02
    rounded to cents. One day less gives 2,242.03 x 5/12 = 934.18.
    """
    hired = date(2006, 3, 1)
    for day, expected in ((30, "934.18"), (31, "1121.02")):
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 8),
                payment_date=date(2026, 8, 31),
                employment=Employment(
                    ccnl_id=_ID,
                    level_code="5",
                    category=_CLERK,
                    contract_type=Permanent(),
                    seniority=SeniorityFact.since(
                        hired, SenioritySource.EMPLOYER_RECORDS
                    ),
                    employment_period=EmploymentPeriod(
                        hired,
                        date(2026, 8, day),
                        TerminationCause.DISMISSAL,
                        disciplinary_dismissal=False,
                    ),
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
            ),
        )
        assert [
            i.amount for i in result.pay_items if i.kind == "loyalty_premium_earning"
        ] == [Decimal(expected)]


@pytest.mark.parametrize(
    ("level", "hired", "amount"),
    [("5", date(2018, 1, 1), "2601.06"), ("3", date(2025, 5, 1), "1140.36")],
    ids=["level-5-one-month", "level-3-half-month"],
)
def test_a_resignation_owes_half_the_notice(
    level: str, hired: date, amount: str
) -> None:
    """Withheld from who leaves without it."""
    result = terminate(
        Leaver(_ID, level, hired, _CLERK),
        date(2026, 3, 31),
        TerminationCause.RESIGNATION,
        training_hours=Decimal(0),
    )

    assert decision(result, "notice_withheld_from_worker").amount == Decimal(amount)
