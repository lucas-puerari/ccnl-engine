"""Passages of level of four CCNLs of the metalworkers and of the goldsmiths.

Cooperatives, CCNL of 22 July 2025, Title II art. 1 point 1.2 (p. 51): "i
lavoratori inquadrati nel livello D1 dopo 18 mesi di ininterrotta permanenza
passeranno al livello D2" (impiegati, B c); an operaio "entro il termine di
36 mesi" (A c); an impiegato at C2 with the diploma "in ogni caso al livello
C3 dopo 24 mesi" (B b).  Minimi from June 2026: D1 1,789.14, D2 1,984.03, C2
2,069.75, C3 2,216.63; 194.89 and 146.88 more a month.

Goldsmiths, CCNL of 18 May 2017, art. 4 C (PDF pp. 37-38): from the second to
the third category after "30 mesi nell'espletamento delle funzioni" in the
production cycle (II c), after "18 mesi di ininterrotta permanenza" for the
administrative work (III c).  Minimi from October 2026: 1,617.24 and
1,781.80; 164.56 more a month.

Confapi, CCNL of 3 July 2017, art. 11 C (p. 83), and Confimi, CCNL of 7 June
2021, art. 10 B (PDF p. 112): from the second to the third category "dopo 36
mesi di prestazione in linee di montaggio", and "dopo 18 mesi di ininterrotta
permanenza" for the administrative work.  Minimi from June 2026: Confapi
1,811.11 and 2,009.48, 198.37 more; Confimi 1,816.13 and 2,013.98, 197.85.

November 2026: hired on 31 May 2025, 18 months end on 30 November 2026; on 30
November 2024, 24; on 31 May 2024, 30; on 30 November 2023, 36.  Hired a day
later, they end in December.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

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
from italian_payroll_engine.employment.fact.passage.rules import LEVEL_PASSAGE_REACHED
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_COOPERATIVES = "metalmeccanica-cooperative"
_CONFAPI = "metalmeccanico-confapi"
_CONFIMI = "metalmeccanico-confimi-pmi"
_GOLDSMITHS = "orafi-argentieri-industria-federorafi"
_IMPIEGATO = WorkerCategory.IMPIEGATO
_OPERAIO = WorkerCategory.OPERAIO


def _november(
    ccnl: str, level: str, category: WorkerCategory, hired: date
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 11),
            payment_date=date(2026, 11, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=Permanent(),
                category=category,
                employment_period=EmploymentPeriod(hired),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(60)),
            facts=PeriodFacts(),
        )
    )


def _notices(result: PeriodResult) -> list[str]:
    return [i.message for i in result.issues if i.code == LEVEL_PASSAGE_REACHED]


def _reached(
    ccnl: str, level: str, category: WorkerCategory, hired: date, words: tuple[str, ...]
) -> None:
    reached = _november(ccnl, level, category, hired)
    later = _november(ccnl, level, category, hired + timedelta(days=1))
    (notice,) = _notices(reached)

    assert [word for word in (*words, "2026-11-30") if word not in notice] == []
    assert not _notices(later)
    assert reached.period_gross == later.period_gross


@pytest.mark.census("metalmeccanica-cooperative")
@pytest.mark.parametrize(
    ("level", "category", "hired", "words"),
    [
        pytest.param(
            "D1",
            _IMPIEGATO,
            date(2025, 5, 31),
            ("from level D1 to level D2 after 18 months", "194.89"),
            id="impiegato-D1",
        ),
        pytest.param(
            "D1",
            _OPERAIO,
            date(2023, 11, 30),
            ("from level D1 to level D2 after 36 months", "194.89"),
            id="operaio-D1",
        ),
        pytest.param(
            "C2",
            _IMPIEGATO,
            date(2024, 11, 30),
            ("from level C2 to level C3 after 24 months", "diploma", "146.88"),
            id="impiegato-C2",
        ),
    ],
)
def test_the_cooperatives(
    level: str, category: WorkerCategory, hired: date, words: tuple[str, ...]
) -> None:
    """The notice from the month the months end in, the pay of the level kept."""
    _reached(_COOPERATIVES, level, category, hired, words)


@pytest.mark.census("orafi-argentieri-industria-federorafi")
@pytest.mark.parametrize(
    ("category", "hired", "words"),
    [
        pytest.param(
            _IMPIEGATO,
            date(2025, 5, 31),
            ("from level 2 to level 3 after 18 months", "second paragraph", "164.56"),
            id="impiegato-2",
        ),
        pytest.param(
            _OPERAIO,
            date(2024, 5, 31),
            ("from level 2 to level 3 after 30 months", "month of trial", "164.56"),
            id="operaio-2",
        ),
    ],
)
def test_the_goldsmiths(
    category: WorkerCategory, hired: date, words: tuple[str, ...]
) -> None:
    """The notice from the month the months end in, the pay of the level kept."""
    _reached(_GOLDSMITHS, "2", category, hired, words)


@pytest.mark.census("metalmeccanico-confapi")
@pytest.mark.parametrize(
    ("category", "hired", "words"),
    [
        pytest.param(
            _IMPIEGATO,
            date(2025, 5, 31),
            ("from level 2 to level 3 after 18 months", "administrative", "198.37"),
            id="impiegato-2",
        ),
        pytest.param(
            _OPERAIO,
            date(2023, 11, 30),
            ("from level 2 to level 3 after 36 months", "assembly lines", "198.37"),
            id="operaio-2",
        ),
    ],
)
def test_confapi(category: WorkerCategory, hired: date, words: tuple[str, ...]) -> None:
    """The notice from the month the months end in, the pay of the level kept."""
    _reached(_CONFAPI, "2", category, hired, words)


@pytest.mark.census("metalmeccanico-confimi-pmi")
@pytest.mark.parametrize(
    ("category", "hired", "words"),
    [
        pytest.param(
            _IMPIEGATO,
            date(2025, 5, 31),
            ("from level 2 to level 3 after 18 months", "administrative", "197.85"),
            id="impiegato-2",
        ),
        pytest.param(
            _OPERAIO,
            date(2023, 11, 30),
            ("from level 2 to level 3 after 36 months", "assembly lines", "197.85"),
            id="operaio-2",
        ),
    ],
)
def test_confimi(category: WorkerCategory, hired: date, words: tuple[str, ...]) -> None:
    """The notice from the month the months end in, the pay of the level kept."""
    _reached(_CONFIMI, "2", category, hired, words)


@pytest.mark.parametrize(
    ("ccnl", "level", "category"),
    [
        pytest.param(
            _COOPERATIVES,
            "C2",
            _OPERAIO,
            marks=pytest.mark.census("metalmeccanica-cooperative"),
            id="cooperatives-operaio-C2",
        ),
        pytest.param(
            _COOPERATIVES,
            "D2",
            _OPERAIO,
            marks=pytest.mark.census("metalmeccanica-cooperative"),
            id="cooperatives-operaio-D2",
        ),
        pytest.param(
            _GOLDSMITHS,
            "3",
            _OPERAIO,
            marks=pytest.mark.census("orafi-argentieri-industria-federorafi"),
            id="goldsmiths-operaio-3",
        ),
    ],
)
def test_the_levels_without_a_passage(
    ccnl: str, level: str, category: WorkerCategory
) -> None:
    """No other level of the two articles moves by the months alone."""
    assert not _notices(_november(ccnl, level, category, date(2010, 1, 1)))
