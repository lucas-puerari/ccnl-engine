"""Igiene ambientale art. 65 lett. B: FASDA, 84.50 EUR a quarter, then 101.

"A decorrere dal versamento trimestrale del 16 ottobre 2023 [...] € 84,50 per
ogni lavoratore dipendente" and, from 1 October 2026, "5,50 euro per 12
mensilità (16,50 euro trimestrali)" more (2025 consolidated text and ipotesi
of 9 December 2025, pp. 165-166): 338 and 404 EUR a year on the employer.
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
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

_HIRED = date(2026, 1, 1)


def _fasda(
    month: int,
    contract: Permanent | FixedTerm | Apprentice | None = None,
    ends: date | None = None,
    hours: int | None = None,
    *,
    probation_until: date | None = None,
    events: tuple[AbsenceEvent, ...] = (),
) -> dict[str, Decimal]:
    """Run the month and return the employer and solidarity FASDA postings.

    Returns:
        The amounts by ledger entry suffix.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="igiene-ambientale-utilitalia",
                level_code="D2" if isinstance(contract, Apprentice) else "C1",
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED, ends, probation_until=probation_until
                ),
                weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(60), contractual_funds=frozenset({"fasda"})
            ),
            facts=PeriodFacts(events=events),
        )
    )
    return {
        e.entry_id.removeprefix("fasda_").split("_")[-1]: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("fasda_")
    }


@pytest.mark.parametrize(
    ("month", "employer", "solidarity"),
    [(9, "28.17", "2.82"), (10, "33.67", "3.37")],
    ids=["september", "october"],
)
@pytest.mark.census("igiene-ambientale-utilitalia")
def test_fasda_charges_a_twelfth_of_the_year(
    month: int, employer: str, solidarity: str
) -> None:
    """338 EUR a year to September 2026, 404 from October, with 10% solidarity."""
    assert _fasda(month) == {
        "er": Decimal(employer),
        "solidarity": Decimal(solidarity),
    }


@pytest.mark.parametrize(
    ("contract", "ends", "hours", "charged"),
    [
        (FixedTerm(renewals=0), date(2026, 12, 30), None, False),
        (FixedTerm(renewals=0), date(2026, 12, 31), None, True),
        (FixedTerm(renewals=0), None, None, True),
        (Permanent(), None, 18, False),
        (Permanent(), None, 19, True),
    ],
    ids=["short-term", "twelve-months", "term-unspecified", "18-hours", "19-hours"],
)
@pytest.mark.census("igiene-ambientale-utilitalia")
def test_fasda_leaves_out_short_terms_and_short_part_time(
    contract: Permanent | FixedTerm, ends: date | None, hours: int | None, charged: bool
) -> None:
    """Art. 65 lett. B c. 2: a fixed term of 12 months, at least 50% of 38 hours."""
    assert _fasda(9, contract, ends, hours) == (_SEPTEMBER if charged else {})


_SEPTEMBER = {"er": Decimal("28.17"), "solidarity": Decimal("2.82")}


@pytest.mark.census("igiene-ambientale-utilitalia")
def test_probation_then_coverage() -> None:
    """A worker still on probation is excluded, not once it has ended."""
    ends = date(2026, 1, 31)
    assert _fasda(1, probation_until=ends) == {}
    assert _fasda(2, probation_until=ends) == _SEPTEMBER


@pytest.mark.census("igiene-ambientale-utilitalia")
def test_contribution_for_apprentices_and_unpaid_leave() -> None:
    """The apprentice and the worker on unpaid leave both remain enrolled."""
    leave = AbsenceEvent(
        date(2026, 9, 1),
        Decimal(152),
        end_date=date(2026, 9, 30),
        working_days=26,
        suspends_accrual=True,
        no_pay_due=True,
    )
    assert _fasda(9, Apprentice(8, track="30m-80-90")) == _SEPTEMBER
    assert _fasda(9, events=(leave,)) == _SEPTEMBER
