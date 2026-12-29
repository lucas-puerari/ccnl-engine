"""Fifteen days of notice in a seasonal business of Turismo Federalberghi.

CCNL Turismo of 20 February 2010:
- art. 205: "Si considerano aziende di stagione quelle [...] che abbiano
  comunque un periodo di chiusura durante l'anno";
- art. 210 (aziende alberghiere, p. 179) and art. 261 (complessi
  turistico-ricettivi dell'aria aperta, p. 199): "Il periodo di preavviso per
  il personale assunto a tempo indeterminato nelle aziende stagionali è di
  quindici giorni."

A level 4 hired in 2016, dismissed on 10 March 2026, has over ten years of
service: art. 187 gives 45 days, to 24 April. The employer that chooses
``seasonal`` for ``seasonal_business`` gives 15 days, to 25 March; the
indemnity of a notice not given is 15/30 of a month in place of 45/30.  The
clauses make no exception for the small hotels, which have a file of their own.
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
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2016, 1, 1)
_ACT = date(2026, 3, 10)


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("options", "days", "last_day"),
    [
        ({}, 45, "2026-04-24"),
        ({"seasonal_business": "ordinary"}, 45, "2026-04-24"),
        ({"seasonal_business": "seasonal"}, 15, "2026-03-25"),
    ],
    ids=["default", "ordinary", "seasonal"],
)
def test_a_seasonal_business_gives_fifteen_days(
    options: dict[str, str], days: int, last_day: str
) -> None:
    """The dismissal of a level 4 over ten years, notice not given."""
    assert _notice("turismo-federalberghi", options) == (
        Decimal(days) / 30,
        last_day,
    )


def test_a_small_seasonal_hotel_gives_them_too() -> None:
    """Art. 210 covers every hotel."""
    options = {"seasonal_business": "seasonal"}
    due = _notice("turismo-federalberghi-alberghi-minori", options)

    assert due == (Decimal("0.5"), "2026-03-25")


def _notice(ccnl_id: str, options: dict[str, str]) -> tuple[object, object]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED, _ACT, TerminationCause.DISMISSAL, False
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), options=options),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(_ACT),)),
        )
    )

    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    return due.inputs["indemnity_months"], due.inputs["notice_last_day"]
