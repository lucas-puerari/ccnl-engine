"""DMO arts. 181 and 182: the parental leave and the daily rests.

Testo Unico of 29 September 2025.  Art. 181 (PDF p. 55): "un'indennità pari al 30
per cento della retribuzione", 80% for the three months of the law, and the leave
does not reduce "ferie, riposi permessi di cui all'art. 141 con decorrenza 1°
novembre 2025", tredicesima and quattordicesima.  Art. 182 (p. 55): "due periodi di
riposo, anche cumulabili, durante la giornata" of an hour each, paid by INPS and
advanced by the employer.

Level IV, 1,823.00 a month:

- April 2026 on leave, thirty days on the pay and its ratei, 1,823.00 x 14 / 12 =
  2,126.83: 30% is 638.05, 80% is 1,701.47;
- ten hours of rest: 10 x 1,823.00 / 168 = 108.51, off the pay and paid back;
- the 14th of June whole with that April in its window, 1,823.00 and the 2.07 of the
  terzo elemento (art. 199), 1,825.07;
- a twelfth of 26, 72 and 32 accrued in April.

Art. 159 (p. 49): "tre giorni di permesso ogni mese, indennizzati a carico
dell'INPS" for whoever assists a person with a serious handicap: 3 x 70.1154 =
210.35 off the pay and back.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    LeaveHours,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.unit.italian_payroll_engine.builders import year_plan

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_CCNL = "dmo-federdistribuzione"
_HIRED = date(2020, 1, 1)
_BORN = date(2025, 6, 1)


def _april(months_taken: int) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        date(2026, 4, 1),
        date(2026, 4, 30),
        _BORN,
        ParentalLeaveTaken(30 * months_taken, 0, 0),
    )


@pytest.mark.parametrize(
    ("months_taken", "paid"),
    [(0, "1701.47"), (3, "638.05")],
    ids=["first-month-80", "fourth-month-30"],
)
def test_the_indemnity_of_a_month(months_taken: int, paid: str) -> None:
    """INPS, advanced by the employer."""
    result = commercio_run(
        _april(months_taken),
        month=4,
        ccnl_id=_CCNL,
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )

    assert amounts(result, "2026-04-regular_evt0_inps") == [Decimal(paid)]
    assert [round(b.accrued * 12, 6) for b in result.leave_balances] == [26, 72, 32]


def test_the_month_of_leave_keeps_the_fourteenth_whole() -> None:
    """April counts as a month of service."""
    year = calculate_competence_year(
        year_plan(
            2026,
            _CCNL,
            "IV",
            events={4: (_april(3),)},
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (fourteenth,) = (
        r.period_gross
        for r in year.period_results
        if r.run is not None and r.run.run_kind.value == "fourteenth"
    )

    assert fourteenth == Decimal("1825.07")


def test_the_daily_rests_of_art_182() -> None:
    """Ten hours in a week: off the pay and paid back by INPS."""
    event = NursingRestEvent(
        tuple(LeaveHours(date(2026, 3, day), Decimal(2)) for day in range(2, 7)),
        _BORN,
    )
    result = commercio_run(event, ccnl_id=_CCNL, level_code="IV")

    for item in ("_abs", "_inps"):
        assert amounts(result, f"2026-03-regular_evt0{item}") == [Decimal("108.51")]


def test_the_permits_of_art_159() -> None:
    """Three days a month at 1,823.00 / 26, paid by INPS; the ferie accrue."""
    days = (date(2026, 3, 2), date(2026, 3, 3), date(2026, 3, 4))
    result = commercio_run(
        DisabilityPermitEvent(days),
        ccnl_id=_CCNL,
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    (decision,) = (d for d in result.decisions if d.capability == "disability_permits")

    assert decision.inputs["deduction"] == Decimal("210.35")
    assert decision.inputs["indemnity"] == Decimal("210.35")
    assert [round(b.accrued * 12, 6) for b in result.leave_balances] == [26, 72, 32]
