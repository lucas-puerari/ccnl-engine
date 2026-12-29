"""Every cell of the notice of Logistica, trasporto merci e spedizione, art. 36.

Testo unico of 6 December 2024, signed 25 September 2025, p. 53, read on the
page image:

- a) impiegati up to five years: "mesi due e quindici giorni per i quadri e
  gli impiegati del 1° livello; mesi uno e quindici giorni per gli impiegati
  del 2° livello; mesi uno per gli impiegati degli altri livelli";
- b) five to ten years: three months and fifteen days, two months, one month
  and fifteen days;
- c) over ten years: four months and fifteen days, two months and fifteen
  days, two months;
- "Il periodo di preavviso decorre dal giorno 1 o dal giorno 16 di ciascun
  mese.  Nel caso di dimissioni da parte dell'impiegato i termini di
  preavviso sono ridotti della metà" (half a day is dropped: 75 days become
  one month and seven days);
- d) "Per gli operai non in prova, sei giorni lavorativi, decorrenti da
  qualsiasi giorno della settimana";
- e) the travelling staff: "qualifica 3 parametri A, B, C, venti giorni di
  calendario [...] qualifica 2 parametri D, E, F quindici giorni di
  calendario decorrenti da qualsiasi giorno della settimana".
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeStart

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_Q, _IMP, _OP = WorkerCategory.QUADRO, WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO
_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"


def _notice(ccnl: str) -> NoticeRules:
    rules = load_ccnl(ccnl).work_rules
    assert rules is not None
    assert rules.notice is not None
    return rules.notice


def _length(
    ccnl: str, level: str, cause: TerminationCause, months: int, cat: WorkerCategory
) -> tuple[int, int, bool, NoticeStart]:
    rules = _notice(ccnl)
    band = rules.band(level, cause, months, cat)
    assert band is not None
    return band.months, band.days, band.working_days, band.starts or rules.starts


_A, _B, _C = 60, 120, 121
_EVERY_LEVEL = ["3S", "3", "4", "5"]


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("level", "cat", "service", "dismissal", "resignation"),
    [
        ("Q", _Q, _A, (2, 15), (1, 7)),
        ("Q", _Q, _B, (3, 15), (1, 22)),
        ("Q", _Q, _C, (4, 15), (2, 7)),
        ("1", _IMP, _A, (2, 15), (1, 7)),
        ("1", _IMP, _B, (3, 15), (1, 22)),
        ("1", _IMP, _C, (4, 15), (2, 7)),
        ("2", _IMP, _A, (1, 15), (0, 22)),
        ("2", _IMP, _B, (2, 0), (1, 0)),
        ("2", _IMP, _C, (2, 15), (1, 7)),
        *[(lv, _IMP, _A, (1, 0), (0, 15)) for lv in _EVERY_LEVEL],
        *[(lv, _IMP, _B, (1, 15), (0, 22)) for lv in _EVERY_LEVEL],
        *[(lv, _IMP, _C, (2, 0), (1, 0)) for lv in _EVERY_LEVEL],
    ],
)
def test_the_impiegati_table_and_its_half_on_resignation(
    level: str,
    cat: WorkerCategory,
    service: int,
    dismissal: tuple[int, int],
    resignation: tuple[int, int],
) -> None:
    """Art. 36 c. 1 a)-c): from the 1st or the 16th, halved on resignation."""
    start = NoticeStart.FIRST_OR_SIXTEENTH
    assert _length(_STAFF, level, _D, service, cat) == (*dismissal, False, start)
    assert _length(_STAFF, level, _R, service, cat) == (*resignation, False, start)


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize("level", ["6J", "6", "5", "4J", "4", "3", "3S", "2", "1"])
@pytest.mark.parametrize("cause", [_D, _R])
def test_the_operai_have_six_working_days(level: str, cause: TerminationCause) -> None:
    """Art. 36 c. 1 d): six working days from any day, at any service."""
    assert _length(_STAFF, level, cause, 200, _OP) == (
        0,
        6,
        True,
        NoticeStart.DAY_AFTER,
    )


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize(
    ("level", "days", "working"),
    [
        *[(lv, 20, False) for lv in ("A3", "B3", "C3")],
        *[(lv, 15, False) for lv in ("D2", "E2", "F2")],
        *[(lv, 6, True) for lv in ("G1", "H1", "I110", "I116", "L110", "L116", "L119")],
    ],
)
@pytest.mark.parametrize("cause", [_D, _R])
def test_the_travelling_staff_by_qualification(
    level: str, days: int, cause: TerminationCause, *, working: bool
) -> None:
    """Art. 36 c. 1 e) for the qualifiche 3 and 2; d) for the first, operai."""
    assert _length(_TRAVEL, level, cause, 200, _OP) == (
        0,
        days,
        working,
        NoticeStart.DAY_AFTER,
    )
