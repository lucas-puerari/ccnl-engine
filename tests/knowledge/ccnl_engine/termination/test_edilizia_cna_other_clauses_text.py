"""Building crafts: fines, damages, advances and the end after a long suspension.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.

- Art. 88 A c) (p. 132): a fine "fino al massimo di 3 ore di retribuzione", 11.24 an
  hour at level 3 and 12.54 at level 5; art. 87: for an absence without a reason
  "3 ore della retribuzione base", 1,426.72 / 173 x 3 = 24.74;
- art. 60 (p. 90): the damages of an impiegato by at most 10% of the stipendio minimo
  a month, 164.60 of 1,646.04; arts. 32 and 88 F (pp. 61 and 133) for the operai;
- art. 12 (p. 35): the advance of a wage guarantee the INPS refuses is set off
  "sulle spettanze dovute all'operaio a qualsiasi titolo", at the end too; after a
  suspension of over two weeks for another reason the operaio leaves "con diritto
  alla corresponsione dell'indennità sostitutiva del preavviso";
- art. 91 (p. 134): up to eight hours a month for a union body at the "normale
  retribuzione", ordinary hours of an operaio.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.events import DisciplinaryFineEvent
from ccnl_engine.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
    WorkerCategory,
)
from tests.knowledge.ccnl_engine.compensation.building_payslips import building_payslip
from tests.knowledge.ccnl_engine.employment.builders import amounts
from tests.knowledge.ccnl_engine.termination.builders import Leaver, decision, terminate

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_ID = "edilizia-artigianato-cna"
_THIRD, _FIFTH = f"{_ID} 3 operaio", f"{_ID} 5 impiegato"


@pytest.mark.parametrize(
    ("worker", "hours", "absence", "withheld"),
    [
        (_THIRD, 173, False, "33.72"),
        (_THIRD, 173, True, "24.74"),
        (_FIFTH, None, False, "37.61"),
        (_FIFTH, None, True, "28.54"),
    ],
    ids=["operaio", "operaio_absent", "impiegato", "impiegato_absent"],
)
def test_the_most_of_a_fine(
    worker: str, hours: int | None, absence: bool, withheld: str
) -> None:
    """Fifty euro are cut to three hours, off the net alone."""
    fine = DisciplinaryFineEvent(
        date(2026, 3, 10), Decimal(50), unjustified_absence=absence
    )
    plain = building_payslip(worker, hours=hours)
    fined = building_payslip(worker, hours=hours, events=(fine,))
    assert fined.period_gross == plain.period_gross
    assert amounts(fined, "disciplinary_fine") == [Decimal(withheld)]


def _owed(total: str, installment: str) -> PersonalWithholding:
    return PersonalWithholding(
        "sum",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal(total),
        Decimal(installment),
        whole_at_end=True,
    )


@pytest.mark.parametrize(
    ("worker", "hours", "ended", "withheld"),
    [
        (_FIFTH, None, None, "164.60"),
        (_THIRD, 173, None, "164.60"),
        (_THIRD, 173, date(2026, 3, 31), "400.00"),
    ],
    ids=["damage_impiegato", "operaio_a_month", "operaio_at_the_end"],
)
def test_the_sums_taken_back(
    worker: str, hours: int | None, ended: date | None, withheld: str
) -> None:
    """400.00 of a damage or of an advance refused: by the month, whole at the end."""
    result = building_payslip(
        worker, hours=hours, ended=ended, withholdings=(_owed("400.00", "164.60"),)
    )
    assert amounts(result, "personal_withholding") == [Decimal(withheld)]


def test_the_end_after_a_long_suspension() -> None:
    """The caller states the reason: the notice of a dismissal, seven working days."""
    worker = Leaver(_ID, "3", date(2025, 5, 1), WorkerCategory.OPERAIO)
    result = terminate(
        worker, date(2026, 6, 10), TerminationCause.RESIGNATION, just_cause=True
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal("622.01")


def test_the_hours_of_a_union_body_are_ordinary() -> None:
    """Eight hours of permit and 165 of work are the pay of 173."""
    permit = building_payslip(_THIRD, hours=165 + 8)
    assert permit.period_gross == Decimal("2410.91")
