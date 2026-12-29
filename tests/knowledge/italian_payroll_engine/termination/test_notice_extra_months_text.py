"""The indemnity in lieu of notice carries the ratei of the 13th and 14th.

Art. 2121 c.c. computes the indemnity of art. 2118 "computando le provvigioni,
i premi di produzione [...] ed ogni altro compenso di carattere continuativo".
Two clauses do not name the extra months and do not leave them out:

- Impiegati agricoli art. 51 (PDF p. 48): "pari all'importo della retribuzione
  globale corrispondente al periodo di omesso preavviso".  Level 6 hired on 1
  January 2025, dismissed on 31 January 2026, one month from the middle or the
  end of a month: 1217.23 x 14 / 12 = 1420.10;
- Sanità art. 53 c. 9 (p. 81): "la retribuzione fissa e le stesse voci di
  trattamento accessorio" of a hospital stay.  SUPPORTO, two months: tabellare
  1701.59, advance 17.02 and qualification 9.55, 1728.16 x 13 / 12 x 2 = 3744.35.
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
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)

_HIRED, _ENDED = date(2025, 1, 1), date(2026, 1, 31)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "category", "amount"),
    [
        ("impiegati-tecnici-agricoli", "6", WorkerCategory.IMPIEGATO, "1420.10"),
        ("sanita-aran", "SUPPORTO", None, "3744.35"),
    ],
    ids=["impiegati-agricoli", "sanita"],
)
def test_the_indemnity_has_the_ratei(
    ccnl_id: str, level: str, category: WorkerCategory | None, amount: str
) -> None:
    """The month is one twelfth of the year with its extra months."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=_ENDED,
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED,
                    _ENDED,
                    ended_by=TerminationCause.DISMISSAL,
                    just_cause=False,
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(_ENDED),)),
        )
    )

    assert [i.amount for i in result.pay_items if "notice" in i.kind] == [
        Decimal(amount)
    ]
