"""Art. 72 and its notes for the birra e malto and the avicoli, PDF pp. 148-150.

Every cell of the tables, read through the bundle bands:

- impiegati, "Giorni di calendario" by level and seniority (under 3 years,
  3 to 7, over 7); "Per il caso di dimissioni, i termini anzidetti sono
  ridotti alla metà", a half day rounded down;
- intermedi, the same days for either cause (under 4 years, 4 to 7, over 7);
- operai, "giorni 12 di calendario ... fino a 4 anni compiuti" and
  "giorni 20 ... oltre i 4 anni compiuti", either cause;
- birra e malto: longer impiegati terms and intermedi bands of 3 and 6 years;
- avicoli: months by level (under 4 years, over 4), halved on resignation.
"""

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_IMPIEGATI = (
    {"1S": (90, 120, 150), "1": (90, 120, 150), "2": (40, 60, 90)}
    | dict.fromkeys(("3", "3A"), (30, 45, 60))
    | dict.fromkeys(("4", "5"), (20, 40, 50))
)
_BIRRA = (
    {"1S": (90, 120, 150), "1": (90, 120, 150), "2": (55, 75, 105)}
    | dict.fromkeys(("3", "3A"), (40, 50, 75))
    | dict.fromkeys(("4", "5"), (30, 45, 60))
)
_AVICOLI = (
    dict.fromkeys(("1S", "1"), ((2, 0), (3, 0)))
    | {"2": ((1, 0), (1, 15))}
    | dict.fromkeys(("3", "3A", "4", "5", "6"), ((0, 15), (1, 0)))
)


def _term(
    subsector: str | None,
    level: str,
    cause: TerminationCause,
    months: int,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    roles: frozenset[str] = frozenset(),
) -> tuple[int, int]:
    work = load_ccnl("alimentari-federalimentare").work_rules
    assert work is not None
    rules = work.notice if subsector is None else work.subsector_rules[subsector].notice
    assert rules is not None
    band = rules.band(level, cause, months, category, roles=roles)
    assert band is not None
    return band.months, band.days


def _half(days: int) -> tuple[int, int]:
    return 0, days // 2


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("subsector", "table"),
    [(None, _IMPIEGATI), ("birra_malto", _BIRRA)],
    ids=["general", "birra_malto"],
)
def test_the_impiegati_tables(
    subsector: str | None, table: dict[str, tuple[int, int, int]]
) -> None:
    """Days by level and seniority; a resignation owes half."""
    for level, days in table.items():
        for months, expected in zip((24, 60, 90), days, strict=True):
            assert _term(subsector, level, _D, months) == (0, expected), (level, months)
            assert _term(subsector, level, _R, months) == _half(expected), (
                level,
                months,
            )


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("subsector", "seniority", "table"),
    [
        (None, (24, 60, 90), {"2": (30, 55, 70), "3A": (15, 30, 45)}),
        ("birra_malto", (24, 48, 80), {"2": (40, 55, 70), "3A": (15, 30, 45)}),
    ],
    ids=["general", "birra_malto"],
)
def test_the_intermedi_tables(
    subsector: str | None,
    seniority: tuple[int, int, int],
    table: dict[str, tuple[int, int, int]],
) -> None:
    """The same days for a dismissal and a resignation."""
    intermedio = frozenset({"intermedio"})
    for level, days in table.items():
        for months, expected in zip(seniority, days, strict=True):
            for cause in (_D, _R):
                assert _term(subsector, level, cause, months, roles=intermedio) == (
                    0,
                    expected,
                )


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    "subsector", [None, "birra_malto"], ids=["general", "birra_malto"]
)
def test_the_operai_terms(subsector: str | None) -> None:
    """12 calendar days up to 4 years, 20 beyond, either cause."""
    for months, expected in ((24, 12), (60, 20)):
        for cause in (_D, _R):
            assert _term(subsector, "5", cause, months, WorkerCategory.OPERAIO) == (
                0,
                expected,
            )


@pytest.mark.census("alimentari-federalimentare")
def test_the_avicoli_table() -> None:
    """Months by level, 4 years the step; "ridotti della metà" on resignation."""
    halves = {
        (2, 0): (1, 0),
        (3, 0): (1, 15),
        (1, 0): (0, 15),
        (1, 15): (0, 22),
        (0, 15): (0, 7),
    }
    for level, terms in _AVICOLI.items():
        for months, expected in zip((24, 60), terms, strict=True):
            assert _term("avicoli", level, _D, months) == expected, (level, months)
            assert _term("avicoli", level, _R, months) == halves[expected], (
                level,
                months,
            )
