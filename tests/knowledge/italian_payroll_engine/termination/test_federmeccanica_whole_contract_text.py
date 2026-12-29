"""Federmeccanica 22 November 2025, clauses the run settles with its common rules.

- Tit. III art. 5 (PDF pp. 113-114): 104 hours of permits a year, 124 in the
  steel sector, 8 more on 15 weekly shifts with the night.
- Tit. III art. 10 (p. 124): "un periodo di ferie retribuito pari a 4
  settimane", 20 days of a week of five; "la frazione di mese superiore ai 15
  giorni" is a whole month.
- Tit. VII art. 1 (p. 187): losses and damages "potrà essere trattenuto
  ratealmente sulla retribuzione con quote non superiori al 10 per cento", the
  rest at the end on what is due.  The caller states the instalment.
- Tit. VII art. 8 d) (p. 188): "sospensione dal lavoro e dalla retribuzione
  fino ad un massimo di tre giorni": 24 hours of a C3 with
  one scatto, 2,241.07 / 173 = 12.954, are 310.90.
- Tit. VIII art. 4 (p. 193): at the death of the worker the indemnity in place
  of the notice is due, as at a dismissal.
- Apprenticeship annex art. 11 (p. 227): an absence of more than thirty days
  prolongs the contract, so the 36th month of service comes later: 95% of
  2,211.43 is 2,100.86.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import DISCIPLINARY_SUSPENSION
from italian_payroll_engine.events import (
    AbsenceEvent,
    LeaveBucket,
    NoticeIndemnityEvent,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    PersonalWithholding,
    PersonalWithholdingKind,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")


@pytest.mark.parametrize(
    ("subsector", "shifts", "hours"),
    [("general", False, "104"), ("general", True, "112"), ("steel", False, "124")],
    ids=["all", "shifts", "steel"],
)
def test_the_permits_of_a_year(subsector: str, *, shifts: bool, hours: str) -> None:
    """The yearly hours by sector and shifts."""
    result = run(6, subsector=subsector, qualifying_shifts=shifts)
    balances = result.closing_state.accrual.leave.balances
    (permits,) = (b for b in balances if b.bucket is LeaveBucket.ROL)

    assert permits.accrued_twelfths == Decimal(hours)


@pytest.mark.parametrize(
    ("hired", "days"),
    [(date(2024, 1, 1), 20), (date(2026, 6, 15), 20), (date(2026, 6, 16), 0)],
    ids=["whole-month", "sixteen-days", "fifteen-days"],
)
def test_the_ferie_of_a_year(hired: date, days: int) -> None:
    """Four weeks; more than fifteen days of a month are a month."""
    balances = run(6, hired=hired).closing_state.accrual.leave.balances
    (ferie,) = (b for b in balances if b.bucket is LeaveBucket.FERIE)

    assert ferie.accrued_twelfths == days


def test_the_suspension_as_a_sanction_takes_off_its_pay() -> None:
    """Three days, 24 hours at 12.954."""
    suspension = AbsenceEvent(
        date(2026, 6, 8),
        Decimal(24),
        hourly_rate=Decimal("12.954"),
        end_date=date(2026, 6, 10),
        reason=DISCIPLINARY_SUSPENSION,
    )
    assert run(6, suspension).unpaid_absence_deduction == Decimal("310.90")


def test_a_death_owes_the_notice_of_a_dismissal() -> None:
    """The heirs have the indemnity art. 2122 c.c. names."""
    day = date(2026, 6, 30)
    death = run(
        6, NoticeIndemnityEvent(day), ended=day, ended_by=TerminationCause.DEATH
    )
    dismissal = run(6, NoticeIndemnityEvent(day), ended=day)

    owed = paid(death, "_evt0")
    assert owed == paid(dismissal, "_evt0")
    assert owed > 0


def test_a_prolonged_apprenticeship_keeps_its_last_percentage() -> None:
    """Two months of sickness: the months of service stay under 36."""
    result = run(
        6,
        hired=date(2023, 5, 1),
        apprentice=Apprentice(35, track="professionalizzante_36"),
    )

    assert paid(result, "base_salary_2026-06-regular") == Decimal("2100.86")


@pytest.mark.parametrize(
    ("ended", "taken"),
    [(None, 200), (date(2026, 6, 30), 600)],
    ids=["month", "end"],
)
def test_a_damage_is_withheld_by_instalments(ended: date | None, taken: int) -> None:
    """The instalment stated in the month, all of it at the end."""
    damage = PersonalWithholding(
        "damage",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 6, 1),
        date(2026, 6, 1),
        Decimal(600),
        Decimal(200),
        whole_at_end=True,
    )
    result = run(6, ended=ended, withholdings=(damage,))

    assert [
        d.amount for d in result.decisions if d.inputs.get("withholding_id") == "damage"
    ] == [Decimal(taken)]
    assert result.period_gross == run(6, ended=ended).period_gross
