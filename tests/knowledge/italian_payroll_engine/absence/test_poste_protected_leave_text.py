"""Poste arts. 22, 24, 35, 42 and 43: sickness limits and protected leave.

Art. 43 IX B.1, p. 119: "un'indennità pari all'80% della retribuzione per due
mesi di congedo fruiti entro il sesto anno".  Level C, September 2026, on
1,957.42 x 14 / 12 = 2,283.66: 685.10 from INPS (30%) and 1,141.83 from the
company; with 45 of the 60 days used 2,283.6567 x 50% x 15/30 = 570.91.
Art. 35 F II, p. 95: two months
more for the victims of violence "pari al 50%": 978.71.  Art. 42 II, p. 115:
150 hours of study in two years.

Art. 24, p. 70: an apprentice is paid for a third of the apprenticeship, 365
days of 36 months: ill from 1 September 2025, August 2026 is paid, September
is not.  Art. 22 XIII, p. 58: a fixed term for a fifth of the contract: of 306
days, 61: ill from 1 July 2026, paid until 30 August, 25 of the 26 days of
August: minimo 1,381.56 x 25/26 = 1,328.42, contingenza 524.86 x 25/26 = 504.67,
in all 1,833.09.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    FixedTerm,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("poste-italiane-k700")

_AGREEMENT = "poste-italiane-k700"
_WORKER = {"level_code": "C", "category": WorkerCategory.IMPIEGATO}
_FIRST = date(2026, 9, 1)
_LAST = date(2026, 9, 30)


@pytest.mark.parametrize(
    ("used", "company"),
    [(0, "1141.83"), (45, "570.91"), (60, None)],
    ids=["first-month", "fifteen-days-left", "used"],
)
def test_the_month_at_eighty_per_cent(used: int, company: str | None) -> None:
    """Art. 43 IX B.1: the company adds 50% to the 30% of INPS."""
    leave = ParentalLeaveEvent(
        _FIRST,
        _LAST,
        date(2024, 5, 1),
        ParentalLeaveTaken(own_days=60, enhanced_days=60, shared_days=60),
        topped_up_days_before=used,
    )
    result = run("regular", 9, ccnl=_AGREEMENT, events=(leave,), employment=_WORKER)
    assert amount(result, "_evt0_inps") == Decimal("685.10")
    added = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0_intg")]
    assert added == ([] if company is None else [Decimal(company)])


def _beyond(
    before: int, *, income: int | None = 30_000, born: date = date(2024, 5, 1)
) -> ParentalLeaveEvent:
    """Return September past the months of the law, all taken by the couple.

    Returns:
        The leave, with the days the company already paid.
    """
    return ParentalLeaveEvent(
        _FIRST,
        _LAST,
        born,
        ParentalLeaveTaken(own_days=90, enhanced_days=60, shared_days=90),
        topped_up_days_before=before,
        individual_income=None if income is None else Decimal(income),
    )


def _leave_pay(leave: ParentalLeaveEvent) -> tuple[Decimal, Decimal]:
    """Return what INPS and the company pay in September.

    Returns:
        The two amounts, zero without an item.
    """
    result = run("regular", 9, ccnl=_AGREEMENT, events=(leave,), employment=_WORKER)
    found = {i.item_id.rsplit("_", 1)[-1]: i.amount for i in result.pay_items}
    return found.get("inps", Decimal(0)), found.get("intg", Decimal(0))


@pytest.mark.parametrize(
    ("leave", "inps", "company"),
    [
        (_beyond(60), "0", "587.23"),
        (_beyond(105), "0", "293.61"),
        (_beyond(120), "0", "0"),
        (_beyond(60, income=15_000), "685.10", "0"),
        (_beyond(60, income=None), "0", "0"),
        (_beyond(0), "0", "1826.93"),
    ],
    ids=[
        "first-month",
        "fifteen-days-left",
        "used",
        "low-income",
        "income-unknown",
        "within-the-first-two",
    ],
)
def test_the_two_months_of_the_company(
    leave: ParentalLeaveEvent, inps: str, company: str
) -> None:
    """Art. 43 IX B.2, p. 119: 30% of 1,957.42 is 587.23, where INPS pays nothing.

    Under 2.5 x 7,954.05 of income INPS pays 30% of 2,283.66, 685.10 (letter
    A).  A month of the first two is at 80% (B.1): 1,826.93.
    """
    assert _leave_pay(leave) == (Decimal(inps), Decimal(company))


_SIXTH_BIRTHDAY = date(2020, 9, 16)


@pytest.mark.parametrize(
    ("leave", "company"),
    [
        (_beyond(60, born=_SIXTH_BIRTHDAY), "293.61"),
        (
            replace(
                _beyond(0, born=_SIXTH_BIRTHDAY),
                taken=ParentalLeaveTaken(own_days=60, enhanced_days=60, shared_days=60),
            ),
            "570.91",
        ),
        (
            replace(
                _beyond(60, born=date(2015, 3, 1)), entered_family_on=date(2024, 5, 1)
            ),
            "587.23",
        ),
    ],
    ids=["company", "top-up", "adopted"],
)
def test_the_sixth_year_of_the_child(leave: ParentalLeaveEvent, company: str) -> None:
    """Art. 43 IX B, pp. 119-120: "entro il sesto anno di vita del bambino".

    Six years old on 16 September 2026: fifteen days of the month.  An adopted
    child counts "dall'ingresso del minore nel nucleo familiare".
    """
    assert _leave_pay(leave)[1] == Decimal(company)


def test_a_single_parent_has_the_two_months() -> None:
    """Art. 43 IX B: "a ciascun dipendente", 1,141.83 over the 685.10 of INPS."""
    taken = ParentalLeaveTaken(own_days=60, enhanced_days=60, shared_days=0)
    leave = replace(_beyond(0), taken=taken, single_parent=True)
    assert _leave_pay(leave) == (Decimal("685.10"), Decimal("1141.83"))


def test_a_day_by_the_hour_of_the_company() -> None:
    """Art. 43 VI and IX B.2: two halves of a day, 1,957.42 / 30 x 30% = 19.57."""
    leave = HourlyParentalLeaveEvent(
        hours=tuple(LeaveHours(date(2026, 9, day), Decimal("3.6")) for day in (1, 2)),
        child_born_on=date(2024, 5, 1),
        taken=ParentalLeaveTaken(own_days=90, enhanced_days=60, shared_days=90),
        average_daily_hours=Decimal("7.2"),
        topped_up_days_before=Decimal(60),
        individual_income=Decimal(30_000),
    )
    result = run("regular", 9, ccnl=_AGREEMENT, events=(leave,), employment=_WORKER)
    assert amount(result, "_evt0_intg") == Decimal("19.57")


def test_a_month_more_for_a_victim_of_violence() -> None:
    """Art. 35 F II: after the 90 days of the law, half of the month."""
    month = (_FIRST + timedelta(days=i) for i in range(30))
    leave = GenderViolenceLeaveEvent(
        days=tuple(d for d in month if d.weekday() < 5), days_taken_before=Decimal(90)
    )
    result = run("regular", 9, ccnl=_AGREEMENT, events=(leave,), employment=_WORKER)
    assert result.paid_gross == Decimal("978.71")


def test_the_hours_of_study() -> None:
    """Art. 42 II: seven hours paid with the month, refused past 150."""

    def _paid(before: int) -> Decimal:
        hours = StudyPermitEvent(
            event_date=_FIRST,
            kind=StudyPermitKind.RIGHT_TO_STUDY,
            hours=Decimal(7),
            hours_taken_before=Decimal(before),
        )
        return run(
            "regular", 9, ccnl=_AGREEMENT, events=(hours,), employment=_WORKER
        ).paid_gross

    assert _paid(143) == Decimal("1957.42")
    with pytest.raises(InvalidInputError, match="6 left of the 150"):
        _paid(144)


@pytest.mark.parametrize(
    ("month", "paid"), [(8, "1556.40"), (9, "0.00")], ids=["august", "september"]
)
def test_the_sickness_of_an_apprentice(month: int, paid: str) -> None:
    """Art. 24, Trattamento normativo c. II: 365 days of pay in 36 months."""
    result = run(
        "regular",
        month,
        hired=date(2024, 11, 1),
        ccnl=_AGREEMENT,
        events=(SicknessEpisode("s", date(2025, 9, 1), _LAST),),
        employment={
            "level_code": "E",
            "category": WorkerCategory.IMPIEGATO,
            "contract_type": Apprentice(months_elapsed=22),
        },
    )
    assert result.paid_gross == Decimal(paid)


@pytest.mark.parametrize(
    ("month", "paid"), [(8, "1833.09"), (9, "0.00")], ids=["august", "september"]
)
def test_the_sickness_of_a_fixed_term(month: int, paid: str) -> None:
    """Art. 22 XIII: 61 of the 306 days of the contract."""
    result = run(
        "regular",
        month,
        hired=date(2026, 3, 1),
        ccnl=_AGREEMENT,
        events=(SicknessEpisode("s", date(2026, 7, 1), _LAST),),
        employment={
            **_WORKER,
            "contract_type": FixedTerm(
                planned_months=10, term_ends_on=date(2026, 12, 31)
            ),
        },
    )
    assert result.paid_gross == Decimal(paid)


def test_a_day_for_a_worker_with_a_disability() -> None:
    """Art. 44, p. 122: the permits of L. 104/1992 art. 33, a 26th paid by INPS."""
    permit = DisabilityPermitEvent(days=(date(2026, 9, 9),))
    result = run("regular", 9, ccnl=_AGREEMENT, events=(permit,), employment=_WORKER)
    assert amount(result, "_evt0_abs") == Decimal("75.29")
    assert amount(result, "_evt0_inps") == Decimal("75.29")


def test_the_leave_for_a_disabled_relative() -> None:
    """Art. 35 B, p. 93: "un'indennità corrispondente all'ultima retribuzione".

    With the twelfths, 2,283.66 x 12 / 365 x 30 days = 2,252.37 (D.Lgs.
    151/2001 art. 42 c. 5-ter).
    """
    leave = ExtraordinaryLeaveEvent(_FIRST, _LAST)
    result = run("regular", 9, ccnl=_AGREEMENT, events=(leave,), employment=_WORKER)
    assert result.paid_gross == Decimal("2252.37")
