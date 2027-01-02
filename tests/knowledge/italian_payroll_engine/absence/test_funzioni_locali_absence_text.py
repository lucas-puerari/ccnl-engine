"""Comparto Funzioni Locali: what an unpaid day and a strike take off, by hand.

CCNL 16.11.2022 (pages of the PDF), in force for what the later ones leave:

- Art. 74 cc. 3-4 (p. 95): "la corrispondente retribuzione mensile" over 156 an
  hour and over 26 a day.
- Art. 74 c. 2 (pp. 94-95): lett. c) is the individual monthly pay; the indennità
  di comparto is in lett. d) alone.
- Art. 83 c. 1 (p. 103): the hour of a strike is that of lett. c).

An Istruttore has 2,051.69 a month in March 2026: 2,019.63 of tabellare and 32.06
of indennità di comparto.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisciplinaryFineEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-locali-aran")

_DAY = date(2026, 3, 2)


def _run(
    *events: AbsenceEvent | DisciplinaryFineEvent | WorkInjuryEvent,
    elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        employer=EmployerProfile(Headcount(20), inail_rate=Decimal(4)),
        month=3,
        individual_elements=elements,
    )


def _off(
    hours: str,
    days: int | None,
    reason: str | None,
    elements: tuple[IndividualElement, ...] = (),
) -> Decimal:
    """Return what an absence takes off the month.

    Returns:
        The amount of its deduction.
    """
    absence = AbsenceEvent(
        _DAY,
        Decimal(hours),
        end_date=None if days is None else _DAY + timedelta(days=days - 1),
        working_days=days,
        no_pay_due=False,
        suspends_accrual=False,
        reason=reason,
    )
    items = _run(absence, elements=elements).pay_items
    return sum((i.amount for i in items if i.kind == "absence_deduction"), Decimal(0))


@pytest.mark.parametrize(
    ("hours", "days", "off"),
    [
        ("7.2", 1, "78.91"),
        ("36", 5, "394.56"),
        ("2", None, "26.30"),
        ("7.2", None, "78.91"),
    ],
    ids=["a-day", "a-week", "two-hours", "a-day-in-hours"],
)
def test_an_unpaid_absence_takes_off_the_whole_pay(
    hours: str, days: int | None, off: str
) -> None:
    """2,051.69 / 26 is 78.91 a day, / 156 is 13.1519 an hour, up to the day."""
    assert gross_before_public_tfr(_run()) == Decimal("2051.69")
    assert _off(hours, days, None) == Decimal(off)


@pytest.mark.parametrize(
    ("hours", "days", "off"),
    [("7.2", 1, "77.68"), ("2", None, "25.89"), ("7", None, "90.62")],
    ids=["a-day", "two-hours", "seven-hours"],
)
def test_a_strike_leaves_the_comparto_allowance(
    hours: str, days: int | None, off: str
) -> None:
    """2,019.63 / 26 is 77.68 a day, / 156 is 12.9464 for each hour of a short one."""
    assert _off(hours, days, "strike") == Decimal(off)


@pytest.mark.parametrize(
    ("code", "off"),
    [
        ("differenziale", "27.17"),
        ("ria", "27.17"),
        ("posizione_eq", "27.17"),
        ("assegno_personale_continuativo", "27.17"),
        ("tempo_potenziato_ridotto", "25.89"),
    ],
)
def test_a_short_strike_takes_off_the_individual_pay_too(code: str, off: str) -> None:
    """Art. 83 c. 1, on letter c): (2,019.63 + 100.00) / 156 x 2 = 27.17.

    Pay the letter does not name stays: 2,019.63 / 156 x 2 = 25.89.
    """
    element = IndividualElement(code, Decimal(100))
    assert _off("2", None, "strike", (element,)) == Decimal(off)


@pytest.mark.parametrize(
    ("last", "deduction", "replacement"),
    [
        (2, "0", "0"),
        (3, "78.91", "78.91"),
        (5, "236.73", "236.73"),
        (6, "315.64", "264.35"),
    ],
    ids=["injury-day", "first-waiting-day", "all-waiting-days", "first-inail-day"],
)
def test_injury_waiting_days_and_first_inail_day(
    last: int, deduction: str, replacement: str
) -> None:
    """2022-24 Art. 29(1), p. 41: 2051.69 / 26 per day, waiting days in full.

    On March 6 ordinary INAIL uses the contractual 36-hour week:
    2051.69 / 156 x 36/6 x 13/12 x 60% = 51.29.
    The employer pays 236.73 + (78.91 - 51.29) = 264.35.
    """
    result = _run(WorkInjuryEvent(_DAY, date(2026, 3, last)))
    debits = sum(i.amount for i in result.pay_items if i.kind == "absence_deduction")
    employer_pay = sum(
        i.amount for i in result.pay_items if i.kind == "absence_integration_item"
    )
    assert debits == Decimal(deduction)
    assert employer_pay == Decimal(replacement)
    if last > 2:
        (decision,) = [
            d for d in result.decisions if d.capability == "workplace_injury"
        ]
        offset = Decimal("51.29" if last == 6 else "0")
        assert decision.inputs["indemnity"] == offset
        assert decision.inputs["indemnity_advanced"] == "no"
        assert gross_before_public_tfr(result, paid=True) + offset == Decimal("2051.69")
    assert result.closing_state.accrual.sickness_episodes == ()


@pytest.mark.parametrize(
    ("assessed", "withheld"),
    [("40.00", "40.00"), ("52.61", "51.79")],
    ids=["within-cap", "over-cap"],
)
def test_disciplinary_fine_caps_four_tabular_hours(
    assessed: str, withheld: str
) -> None:
    """2019-2021 Art. 72(3), p. 89: 4 x 2,019.63 / 156 = 51.79."""
    result = _run(DisciplinaryFineEvent(_DAY, Decimal(assessed)))
    assert gross_before_public_tfr(result, paid=True) == Decimal("2051.69")
    assert amounts(result, "disciplinary_fine") == [Decimal(withheld)]
    decision = next(d for d in result.decisions if d.capability == "disciplinary_fine")
    assert decision.inputs["ccnl_cap_hours"] == Decimal(4)
    assert decision.inputs["ccnl_cap"] == Decimal("51.79")


def test_injury_absolute_limit_after_extended_protection() -> None:
    """Art. 29(1), (4), p. 41: zero employer top-up beyond the outer cap."""
    work_rules = load_ccnl("funzioni-locali-aran").work_rules
    assert work_rules is not None
    insured = work_rules.insured_absence
    assert insured is not None
    assert insured.injury is not None
    full, extended, stopped = insured.injury.integration_bands
    start = date(2023, 3, 6)
    assert (full.starts_on(start), full.rate) == (date(2023, 3, 10), Decimal(1))
    assert (extended.starts_on(start), extended.rate) == (
        date(2024, 9, 7),
        Decimal(1),
    )
    assert (stopped.starts_on(start), stopped.rate) == (date(2026, 3, 7), Decimal(0))


@pytest.mark.parametrize(("last", "review"), [(2, False), (3, True)])
def test_injury_extension_needs_review(last: int, review: bool) -> None:
    """The extension becomes provisional on the first day after month 18."""
    result = _run(WorkInjuryEvent(date(2024, 9, 2), date(2026, 3, last)))
    assert any(issue.code == "injury_top_up_open" for issue in result.issues) is review
