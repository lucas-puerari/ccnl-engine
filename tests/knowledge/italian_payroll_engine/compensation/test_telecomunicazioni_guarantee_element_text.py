"""Telecomunicazioni art. 56: the elemento di garanzia retributiva.

Coordinated text of the CCNL of 11 November 2025, PDF p. 125: "un importo annuo
pari a 260€ lordi" to the workers of a firm with no result bonus and nothing
above the CCNL, "in unica soluzione con le competenze del mese di aprile [...]
con riferimento a tanti dodicesimi quanti sono i mesi di servizio prestati dal
lavoratore nell'anno precedente", in proportion to part time; to who leaves
before, "all'atto della liquidazione delle competenze".

C. 1: "ai dipendenti assunti a tempo indeterminato"; c. 2 leaves to the firm
whether fixed-term staff have it.  An apprentice is a permanent worker.

Hired on 1 July 2025 and out on 28 February 2026: six twelfths of 2025, 130.00.
DECLARED READING: the twelfths of the current year are due too, two in
February, 43.33, and six by 20 June, 130.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    PriorYearTaxFacts,
    RunKind,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    events_pay,
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")

_NO_BONUS = {"second_level_premium": False}
_HALF = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


@pytest.mark.parametrize(
    ("month", "employment", "bonus", "paid"),
    [
        (4, {}, False, ["260.00"]),
        (4, _HALF, False, ["130.00"]),
        (4, {}, True, []),
        (3, {}, False, []),
    ],
    ids=["whole-year", "part-time", "firm-with-a-bonus", "not-in-march"],
)
def test_the_element_is_paid_in_april(
    month: int, employment: dict[str, WeeklyHours], bonus: bool, paid: list[str]
) -> None:
    """In service for the whole of 2025."""
    result = run_tlc(
        month, employment=employment, employer={"second_level_premium": bonus}
    )

    assert events_pay(result) == paid


@pytest.mark.parametrize(
    ("lost", "paid"),
    [(0, ["260.00"]), (3, ["195.00"]), (12, [])],  # 260 x 9 / 12
)
def test_the_months_of_an_unprotected_absence_are_not_paid(
    lost: int, paid: list[str]
) -> None:
    """C. 3: "tanti dodicesimi quanti sono i mesi di servizio prestati".

    A month with more than 15 days of work is whole, and "vengono fatti salvi" the
    permits of L. 104/1992 and of art. 7 D.Lgs. 119/2011, the maternity leave and
    the pregnancy at risk: three months of a long sickness of 2025 are not.
    """
    facts = PriorYearTaxFacts(
        pay_above_ccnl=Decimal(0), unprotected_absence_months=lost
    )

    assert events_pay(run_tlc(4, employer=_NO_BONUS, prior_year=facts)) == paid


def test_the_months_lost_are_asked_without_a_block() -> None:
    """Not stated, the whole 260.00 is paid with a notice."""
    result = run_tlc(4, employer=_NO_BONUS)

    (issue,) = [i for i in result.issues if i.fact == "unprotected_absence_months"]
    assert not issue.blocks
    assert events_pay(result) == ["260.00"]


def test_an_unstated_bonus_stops_the_april_run() -> None:
    """The run does not guess whether the firm pays a result bonus."""
    assert "second_level_premium_unknown" in {i.code for i in run_tlc(4).issues}


@pytest.mark.parametrize(
    ("month", "hired", "last", "paid"),
    [
        (2, date(2025, 7, 1), date(2026, 2, 28), ["130.00", "43.33"]),
        (6, date(2025, 1, 1), date(2026, 6, 20), ["130.00"]),
    ],
    ids=["before-april", "after-april"],
)
def test_who_leaves_is_paid_at_the_end(
    month: int, hired: date, last: date, paid: list[str]
) -> None:
    """The twelfths of the year before, if not paid yet, and of this year."""
    result = run_tlc(
        month, kind=RunKind.TERMINATION, hired=hired, ended=last, employer=_NO_BONUS
    )

    assert events_pay(result) == paid


@pytest.mark.parametrize(
    ("contract", "paid"),
    [
        (FixedTerm(renewals=0, planned_months=18), []),
        (Apprentice(months_elapsed=20), ["260.00"]),
    ],
    ids=["fixed-term", "apprentice"],
)
def test_the_element_is_of_the_permanent_staff(
    contract: FixedTerm | Apprentice, paid: list[str]
) -> None:
    """In service for the whole of 2025, in a firm without a bonus."""
    result = run_tlc(4, employment={"contract_type": contract}, employer=_NO_BONUS)

    assert events_pay(result) == paid


def test_a_fixed_term_worker_has_no_twelfths_at_the_end() -> None:
    """Out on 20 June: nothing in place of the 130.00 of the permanent worker."""
    result = run_tlc(
        6,
        kind=RunKind.TERMINATION,
        period=EmploymentPeriod(date(2025, 1, 1), date(2026, 6, 20)),
        employment={"contract_type": FixedTerm(renewals=0, planned_months=18)},
        employer=_NO_BONUS,
    )

    assert events_pay(result) == []
