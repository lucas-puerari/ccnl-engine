"""Area comunicazione: the notice and the end of the employment.

Signed text of 27 February 2018, PDF pages, and renewal of 16 May 2022.

- Art. 63 (p. 53), operai: 50, 40, 30, 25, 20 and 20 working days at levels 2, 3, 4,
  5bis, 5 and 6, and "la retribuzione delle ore lavorative mancanti al compimento del
  preavviso"; art. 60 (p. 52): an hour is the month over 173.
- Art. 70 (p. 57), impiegati: by level and at five and ten years of service.
- Renewal of 2022, p. 9: longer terms in the firms of the ICT.
- Arts. 63 and 70: the pay of the notice, worked or not, "viene computata nella
  retribuzione annua ai fini del trattamento di fine rapporto"; art. 50 (p. 46) leaves
  the rest to the law.

Level 4 hired in 2020, March 2026: 1,808.56 and three increments of 12.65, 1,846.51;
with the tredicesima 2,000.39.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.inputs import (
    DismissalGround,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.comunicazione_cases import CCNL_ID, issues
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_Q = WorkerCategory.QUADRO
_ACT = date(2026, 3, 31)


def _leave(
    category: WorkerCategory,
    firm: str | None = "artigianato",
    **end: Any,  # noqa: ANN401
) -> PeriodResult:
    worker = Leaver(CCNL_ID, "4", date(2020, 1, 1), category, subsector=firm)
    return terminate(worker, _ACT, **end)


@pytest.mark.parametrize(
    ("level", "category", "terms"),
    [
        ("2", _O, ((0, 50),) * 3),
        ("3", _O, ((0, 40),) * 3),
        ("4", _O, ((0, 30),) * 3),
        ("5bis", _O, ((0, 25),) * 3),
        ("5", _O, ((0, 20),) * 3),
        ("6", _O, ((0, 20),) * 3),
        ("1A", _Q, ((2, 15), (3, 15), (4, 15))),
        ("1B", _I, ((2, 15), (3, 15), (4, 15))),
        ("2", _I, ((1, 15), (2, 0), (2, 15))),
        ("3", _I, ((1, 15), (2, 0), (2, 15))),
        ("4", _I, ((1, 0), (1, 15), (2, 0))),
        ("5bis", _I, ((1, 0), (1, 15), (2, 0))),
        ("5", _I, ((1, 0), (1, 15), (2, 0))),
        ("6", _I, ((1, 0), (1, 15), (2, 0))),
    ],
)
def test_the_length_of_the_notice(
    level: str, category: WorkerCategory, terms: tuple[tuple[int, int], ...]
) -> None:
    """After 60, 61 and 121 months, whoever ends the employment."""
    for cause in (TerminationCause.DISMISSAL, TerminationCause.RESIGNATION):
        found = tuple(
            length(CCNL_ID, level, months, category, cause) for months in (60, 61, 121)
        )
        assert found == terms


@pytest.mark.parametrize(
    ("category", "firm", "last", "owed"),
    [
        (_O, "artigianato", "2026-05-19", "2775.10"),
        (_O, None, "2026-05-19", "2775.10"),
        (_O, "pmi_ict", "2026-05-19", "2793.14"),
        (_I, "artigianato", "2026-05-15", "3000.58"),
        (_I, "ict", "2026-06-15", "5000.96"),
        (_I, "pmi", "2026-05-15", "3020.08"),
        (_I, "pmi_ict", "2026-06-15", "5033.46"),
    ],
)
def test_what_the_notice_not_given_is_worth(
    category: WorkerCategory, firm: str | None, last: str, owed: str
) -> None:
    """Dismissed on 31 March 2026, after six years.

    Operaio: 30 working days from Monday 6 April, 30 x 8 / 173 months of 2,000.39.
    Impiegato: a month and a half from 1 April, two and a half in the ICT.  The PMI
    have 1,820.56 a month.  The notice is in the TFR base with the pay of March and
    three twelfths of the tredicesima.
    """
    result = _leave(category, firm)
    due = decision(result, "notice_indemnity_due")
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")

    assert due.amount == Decimal(owed)
    assert due.inputs["notice_last_day"] == last
    assert tfr.inputs["base"] == result.period_gross


def test_an_impiegato_is_asked_whether_the_firm_is_of_the_ict() -> None:
    """An operaio has the same notice in every firm."""
    asked = "notice_regime_unknown"

    assert asked in issues(_leave(_I, None))
    assert asked not in issues(_leave(_O, None))


def test_what_a_resignation_without_notice_costs() -> None:
    """The firm withholds the same days."""
    result = _leave(_O, cause=TerminationCause.RESIGNATION)

    assert decision(result, "notice_withheld_from_worker").amount == Decimal("2775.10")


def test_a_closure_gives_four_weeks_at_least() -> None:
    """Art. 49 (p. 46): 28 days for an operaio of level 5, who has 20 working days."""
    worker = Leaver(CCNL_ID, "5", date(2020, 1, 1), _O, subsector="artigianato")
    result = terminate(worker, _ACT, ground=DismissalGround.CLOSURE)

    assert decision(result, "notice_indemnity_due").inputs["notice_days"] == "28"
