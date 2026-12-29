"""Hours of leave a public employer pays whole, with and without an hourly base.

Five agreements give a verified hour (1/156 of the month), and the hours are
taken off and paid back.  In the other nine the hour is not verified: the month
is that of a month worked, and the run says that the hours have no amount.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InsuredPermitKind,
    LeaveHours,
    NursingRestEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_IMPIEGATO, _DIRIGENTE = WorkerCategory.IMPIEGATO, WorkerCategory.DIRIGENTE
_NOTICE = "public_leave_hours_paid_whole"
_NOT_PRICED = {
    "istruzione-ricerca-aran": ("DOCENTE_SECONDARIA", _IMPIEGATO),
    "universita-aran": ("COLLABORATORE", _IMPIEGATO),
    "universita-tecnologi-aran": ("TECNOLOGO", _IMPIEGATO),
    "enti-ricerca-aran": ("VI", _IMPIEGATO),
    "afam-aran": ("ASSISTENTE", _IMPIEGATO),
    "dirigenza-funzioni-centrali-aran": ("SECONDA_FASCIA", _DIRIGENTE),
    "dirigenza-funzioni-locali-aran": ("DIRIGENTE", _DIRIGENTE),
    "dirigenza-istruzione-ricerca-aran": ("SECONDA_FASCIA", _DIRIGENTE),
    "forze-polizia-ordinamento-civile": ("AGENTE", _IMPIEGATO),
}
#: Two hours: 1,834.56, 2,051.69, 2,174.27, 4,009.26 and 5,606.55 / 156 x 2.
_PRICED = {
    "funzioni-centrali-aran": ("ASSISTENTI", _IMPIEGATO, "23.52"),
    "funzioni-locali-aran": ("ISTRUTTORI", _IMPIEGATO, "26.30"),
    "sanita-aran": ("PROFESSIONISTI", _IMPIEGATO, "27.88"),
    "dirigenza-sanitaria-area-sanita-aran": ("DIRIGENTE", _DIRIGENTE, "51.40"),
    "dirigenza-sanitaria-medico-veterinaria-aran": (
        "DIRIGENTE",
        _DIRIGENTE,
        "71.88",
    ),
}
_HOURS = (LeaveHours(date(2026, 3, 2), Decimal(2)),)
_LEAVES: dict[str, WorkEvent] = {
    "disability": DisabilityPermitEvent((), _HOURS),
    "medical": DisabilityPermitEvent((), _HOURS, kind=InsuredPermitKind.MEDICAL),
    "violence": GenderViolenceLeaveEvent((), _HOURS),
    "rests": NursingRestEvent(_HOURS, date(2025, 6, 1)),
}


def _run(
    ccnl: str, level: str, category: WorkerCategory, *events: WorkEvent
) -> PeriodResult:
    return commercio_run(*events, ccnl_id=ccnl, level_code=level, category=category)


@pytest.mark.parametrize("leave", _LEAVES)
@pytest.mark.parametrize("ccnl", _NOT_PRICED)
def test_hours_without_a_verified_hour_are_said_to_have_no_amount(
    ccnl: str, leave: str
) -> None:
    """The pay is right, nothing is blocked, and no 0.00 is stated as paid."""
    worked = _run(ccnl, *_NOT_PRICED[ccnl])
    result = _run(ccnl, *_NOT_PRICED[ccnl], _LEAVES[leave])

    assert result.period_net == worked.period_net
    assert result.period_employer_cost == worked.period_employer_cost
    (notice,) = (issue for issue in result.issues if issue.code == _NOTICE)
    assert notice.message.startswith("2 hours of leave are paid whole")
    assert result.assurance.blockers == worked.assurance.blockers
    (decision,) = (d for d in result.decisions if d.reason_code == _NOTICE)
    assert decision.amount is None
    assert decision.inputs == {
        "first_day": "2026-03-02",
        "last_day": "2026-03-02",
        "hours_not_priced": Decimal(2),
    }


@pytest.mark.parametrize("leave", _LEAVES)
@pytest.mark.parametrize("ccnl", _PRICED)
def test_hours_with_a_verified_hour_have_their_amount(ccnl: str, leave: str) -> None:
    """Taken off and paid back, without a notice."""
    level, category, two_hours = _PRICED[ccnl]
    result = _run(ccnl, level, category, _LEAVES[leave])

    assert _NOTICE not in {issue.code for issue in result.issues}
    (decision,) = (
        d for d in result.decisions if d.reason_code == "public_employer_pays"
    )
    assert decision.amount == Decimal(two_hours)
