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

from __future__ import annotations

from datetime import date
from decimal import Decimal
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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.pay_item.facade import NoticeIndemnityItem

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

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


def _dismissal(
    level: str,
    contract: Permanent | Apprentice,
    hired: date,
    *,
    just_cause: bool = False,
    subsector: str = "carni",
) -> PeriodResult:
    ended = date(2026, 3, 31)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=ended,
            employment=Employment(
                ccnl_id="alimentari-federalimentare",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=contract,
                employment_period=EmploymentPeriod(hired, ended, _D, just_cause),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(ended),)),
        )
    )


@pytest.mark.census("alimentari-federalimentare")
def test_cash_in_lieu_of_twelve_unworked_days() -> None:
    """Art. 72 pp. 149-150: (2184.22 x 14 - 10.33) / 360 x 12 = 1018.96."""
    result = _dismissal("3", Permanent(), date(2025, 4, 1))
    assert [
        item.amount
        for item in result.pay_items
        if isinstance(item, NoticeIndemnityItem)
    ] == [Decimal("1018.96")]


@pytest.mark.census("alimentari-federalimentare")
def test_disciplinary_dismissal_has_no_notice_indemnity() -> None:
    """Art. 70 p. 147: the pay for unworked notice is zero for just cause."""
    result = _dismissal("3", Permanent(), date(2025, 4, 1), just_cause=True)
    assert not any(isinstance(item, NoticeIndemnityItem) for item in result.pay_items)


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize("subsector", ["carni", "birra_malto", "avicoli"])
def test_notice_in_lieu_on_withdrawal_at_the_end_of_apprenticeship(
    subsector: str,
) -> None:
    """Art. 21 p. 50: (1925.46 x 14 - 10.33) / 360 x 15 = 1122.75."""
    end = date(2026, 3, 31)
    apprentice = Apprentice(
        23, training_ends_on=end, hired_on_unemployment_benefit=False
    )
    result = _dismissal("5", apprentice, date(2024, 4, 1), subsector=subsector)
    (decision,) = [
        row for row in result.decisions if row.reason_code == "notice_indemnity_due"
    ]
    assert decision.inputs["notice_first_day"] == "2026-04-01"
    assert decision.inputs["unworked_days"] == "15"
    assert [
        item.amount
        for item in result.pay_items
        if isinstance(item, NoticeIndemnityItem)
    ] == [Decimal("1122.75")]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("category", "first_day"),
    [(WorkerCategory.OPERAIO, "2026-03-04"), (WorkerCategory.IMPIEGATO, "2026-03-16")],
    ids=["operaio", "impiegato"],
)
def test_the_first_day_of_a_poultry_notice(
    category: WorkerCategory, first_day: str
) -> None:
    """Arts. 72 I and III, p. 150; the poultry note, p. 151, sets the length alone.

    Received on 3 March 2026: an operaio's notice runs "in qualunque giorno
    della settimana", from the 4th; an impiegato's "dalla metà o dalla fine di
    ciascun mese", from the 16th.
    """
    received = date(2026, 3, 3)
    hired = date(2024, 1, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id="alimentari-federalimentare",
                level_code="4",
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, received, _D, False),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector="avicoli"),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(received),)),
        )
    )
    (decision,) = [
        row for row in result.decisions if row.reason_code == "notice_indemnity_due"
    ]
    assert decision.inputs["notice_first_day"] == first_day
