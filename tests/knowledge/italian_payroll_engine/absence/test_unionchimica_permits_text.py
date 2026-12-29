"""Chimica affini PMI: the permits paid in part, the violence leave, the study.

Level D, 2,267.00 a month.  September 2026 has 22 weekdays, 176 hours of eight a day
(art. 24, "retribuzione mensile / ore lavorative del mese"): a day is 103.05.

- Art. 57 D (2009, p. 257): "La retribuzione afferente tali permessi non potrà
  superare il 30%": 72.13 withheld.
- Art. 48 point 4 (23 February 2026, p. 14): in a project financed by the INAIL "è
  anticipata la retribuzione nella misura pari al 60%": 41.22 withheld.
- Art. 7-bis (5 December 2023, p. 5): "un periodo retribuito della durata massima di 5
  mesi", three of them of the law.  A day is 2,267.00 / 25 = 90.68, five 453.40.
- Law 106/2025, from 1 March 2026 (renewal of 2026, p. 13): "dieci ore annue di
  permesso", with no amount: 2,267.00 / 175 x 10 = 129.54 withheld and 66.66% of the
  INPS on 2,267.00 / 26 + 2,267.00 / 300 = 94.7490, / 8 x 10 = 118.44: 78.95.
- Art. 51 B (2009, p. 251): "150 ore triennali pro-capite", paid.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
    StudyPermitEvent,
)
from italian_payroll_engine.leave.study.models import StudyPermitKind
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run,
    ccnl="chimica-affini-pmi-unionchimica",
    level="D",
    hired=date(2026, 1, 1),
    roles=frozenset(),
)
_DAY = date(2026, 9, 9)
_BASE = InpsSicknessBase(Decimal("2267.00"), Decimal(0), paid_days=26)


@pytest.mark.parametrize(
    ("reason", "withheld"),
    [("family_need", "72.13"), ("inail_reinsertion", "41.22"), (None, "103.05")],
    ids=["family", "reinsertion", "unpaid"],
)
def test_a_day_paid_in_part(reason: str | None, withheld: str) -> None:
    """Thirty, sixty and none of the hundred of a day."""
    absence = AbsenceEvent(_DAY, Decimal(8), no_pay_due=False, reason=reason)

    assert paid(run(9, absence, week=(40, 40)), "_evt0") == Decimal(withheld)


@pytest.mark.parametrize("before", [90, 145], ids=["fourth-month", "last-days"])
def test_the_firm_pays_two_months_of_the_leave_for_violence(before: int) -> None:
    """Five days after the ninety of the INPS, whole."""
    days = tuple(date(2026, 9, day) for day in range(7, 12))
    leave = GenderViolenceLeaveEvent(
        days=days, days_taken_before=Decimal(before), violence_base_pay=_BASE
    )
    month = run(9, leave)

    assert paid(month, "_abs") == paid(month, "_own") == Decimal("453.40")


def test_no_day_of_the_leave_for_violence_past_the_five_months() -> None:
    """Ninety days of the law and sixty of the contract."""
    leave = GenderViolenceLeaveEvent(
        days=(_DAY,), days_taken_before=Decimal(150), violence_base_pay=_BASE
    )

    with pytest.raises(InvalidInputError, match="the 60 the CCNL adds"):
        run(9, leave)


def test_the_medical_permits_have_the_pay_of_the_law() -> None:
    """The contract repeats the ten hours and tops up nothing."""
    days = tuple(LeaveHours(date(2026, 9, day), Decimal(5)) for day in (9, 10))
    permit = DisabilityPermitEvent(
        (), days, kind=InsuredPermitKind.MEDICAL, permit_base_pay=_BASE
    )
    month = run(9, permit)

    assert paid(month, "_abshours") == Decimal("129.54")
    assert paid(month, "_inpshours") == Decimal("78.95")
    assert paid(month, "_intg") == 0


def test_the_study_permits_keep_the_month_whole() -> None:
    """The hours of the three years are paid, one more is refused."""
    kind = StudyPermitKind.RIGHT_TO_STUDY
    taken = StudyPermitEvent(_DAY, kind, Decimal(150))
    over = StudyPermitEvent(_DAY, kind, Decimal(150), hours_taken_before=Decimal(1))

    assert run(9, taken).period_gross == run(9).period_gross
    with pytest.raises(InvalidInputError, match="149 left of the 150"):
        run(9, over)
