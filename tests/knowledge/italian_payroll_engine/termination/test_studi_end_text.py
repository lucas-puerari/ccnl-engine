"""Studi professionali: the notice, the end in the prova and the TFR.

Testo ufficiale of April 2026, PDF pages.

- Art. 146 (pp. 129-130): the notice in calendar days, for the dismissal and
  for the resignation, to 5, to 10 and past 10 years.
- Art. 147 (p. 130): "la retribuzione globale di fatto [...] comprensiva dei
  ratei di tredicesima mensilità e quattordicesima mensilità", owed by the side
  that gives no notice.  Art. 50 (p. 76): the same days for a part time.
- Art. 26 (p. 60): an end in the prova, "senza preavviso, con diritto al
  trattamento di fine rapporto ed ai ratei delle mensilità supplementari e
  delle ferie".
- Art. 148 (p. 130): the TFR is due "in ogni caso di risoluzione", on a base
  "composta esclusivamente" of a list without the overtime, the ferie and the
  permits left; art. 42 (p. 74) keeps the supplementary hours out of it.
- Art. 149 (p. 131): paid within 30 days, then 2% over the official rate.
- Art. 131 (p. 120): the conventional seniority, 36 months at most.

Level 3 hired in January 2020: 1,750.37, with the ratei 2,042.10 a month.  Left
on 15 March 2026: 12 days of 26 = 807.87; three twelfths of the 13th, 437.59, and
nine of the 14th, 1,312.78.  TFR base 2,558.24, without 180.18 of ferie and
permits left.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WeeklyHours,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    length,
    terminate,
    tfr_quota,
)
from tests.knowledge.italian_payroll_engine.termination.test_commercio_end_of_employment_text import (  # noqa: E501
    interest,
    notice,
    settled,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")

_CCNL = "studi-professionali-confprofessioni"
_END = date(2026, 3, 15)
_DISMISSAL, _RESIGNATION = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


def _base(result: PeriodResult) -> object:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"]


def _notice(result: PeriodResult) -> list[Decimal]:
    return [
        i.amount
        for i in result.pay_items
        if i.kind == "notice_indemnity_item" or i.item_id.startswith("notice")
    ]


@pytest.mark.parametrize(
    ("level", "dismissal", "resignation"),
    [
        ("Q", (90, 120, 150), (75, 105, 135)),
        ("1", (90, 120, 150), (75, 105, 135)),
        ("2", (60, 90, 120), (60, 90, 120)),
        ("3S", (30, 40, 50), (28, 35, 42)),
        ("3", (30, 40, 50), (28, 35, 42)),
        ("4S", (20, 30, 40), (15, 25, 30)),
        ("4", (20, 30, 40), (15, 25, 30)),
        ("5", (15, 20, 25), (10, 15, 25)),
    ],
)
def test_the_days_of_notice(
    level: str, dismissal: tuple[int, ...], resignation: tuple[int, ...]
) -> None:
    """After 60, 61 and 121 months of service."""
    for cause, days in ((_DISMISSAL, dismissal), (_RESIGNATION, resignation)):
        found = [length(_CCNL, level, months, cause=cause) for months in (60, 61, 121)]
        assert found == [(0, day) for day in days]


@pytest.mark.parametrize(
    ("hired", "cause", "paid"),
    [
        (date(2020, 1, 1), _DISMISSAL, "2722.80"),
        (date(2025, 1, 1), _DISMISSAL, "1990.77"),
        (date(2020, 1, 1), _RESIGNATION, "2173.74"),
    ],
    ids=["dismissed-40-days", "dismissed-30-days", "resigned-35-days"],
)
def test_the_notice_not_given(hired: date, cause: TerminationCause, paid: str) -> None:
    """2,042.10 x 40 / 30; 1,706.37 x 14 / 12.

    Of the 2,382.45 of the 35 days the pay of the month covers 2,173.74.
    """
    assert _notice(terminate(Leaver(_CCNL, "3", hired), _END, cause)) == [Decimal(paid)]


def test_a_dismissal_for_a_cause_pays_no_notice() -> None:
    """The ratei and the TFR stay due."""
    result = terminate(Leaver(_CCNL, "3", date(2020, 1, 1)), _END, just_cause=True)

    assert _notice(result) == []
    assert amounts(result, "extra_month_thirteenth") == [Decimal("437.59")]
    assert tfr_quota(result)


def test_the_notice_of_a_part_timer() -> None:
    """The same 40 days, of half the pay: 1,361.41."""
    result = commercio_run(
        NoticeIndemnityEvent(date(2026, 3, 31)),
        ccnl_id=_CCNL,
        level_code="3",
        employment_period=EmploymentPeriod(
            date(2020, 1, 1), date(2026, 3, 31), _DISMISSAL, just_cause=False
        ),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert _notice(result) == [Decimal("1361.41")]


@pytest.mark.parametrize(
    ("months", "paid"),
    [(None, "2016.43"), (24, "2688.58"), (60, "2688.58")],
    ids=["none", "two-titles", "limit-of-36"],
)
def test_the_conventional_seniority(months: int | None, paid: str) -> None:
    """Hired in January 2022: 24 months take the service past five years."""
    assert notice(date(2022, 1, 1), months, employment=(_CCNL, "3")) == Decimal(paid)


def test_an_end_in_the_probation() -> None:
    """2 to 20 March: 1,115.70, a twelfth of each institute and the TFR."""
    result = terminate(
        Leaver(_CCNL, "3", date(2026, 3, 2)), date(2026, 3, 20),
        probation_until=date(2026, 6, 1),
    )  # fmt: skip

    assert _notice(result) == []
    assert amounts(result, "extra_month_") == [Decimal("142.20")] * 2
    assert amounts(result, "leave_ferie") == [Decimal("120.32")]
    assert _base(result) == Decimal("1400.10")


@pytest.mark.parametrize("cause", [_DISMISSAL, _RESIGNATION])
def test_the_base_of_the_tfr_at_the_end(cause: TerminationCause) -> None:
    """Pay, scatti and extra months; not the ferie and the permits left."""
    result = terminate(Leaver(_CCNL, "3", date(2020, 1, 1)), _END, cause)

    assert amounts(result, "leave_ferie") == [Decimal("123.42")]
    assert _base(result) == Decimal("2558.24")


@pytest.mark.parametrize(
    ("event", "week"),
    [
        (OvertimeEvent(date(2026, 3, 10), Decimal(2)), 40),
        (HolidayWorkEvent(date(2026, 3, 19), hours=Decimal(8), regular=True), 40),
        (
            OvertimeEvent(
                date(2026, 3, 10), Decimal(4), kind=OvertimeKind.SUPPLEMENTARY
            ),
            20,
        ),
    ],
    ids=["overtime", "holiday", "supplementary"],
)
def test_the_work_out_of_the_base(event: WorkEvent, week: int) -> None:
    """The month alone is in the base."""
    result = commercio_run(
        event,
        ccnl_id=_CCNL,
        level_code="3",
        weekly_hours=WeeklyHours(Decimal(week)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert _base(result) == (Decimal("1750.37") if week == 40 else Decimal("875.19"))
    assert "supplement_regularity_unstated" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("paid_on", "due"),
    [(date(2026, 4, 30), "0"), (date(2026, 5, 30), "14.79")],
    ids=["thirtieth-day", "thirty-days-late"],
)
def test_the_interest_of_a_tfr_paid_late(paid_on: date, due: str) -> None:
    """4,500 x (2% + 2%) x 30 / 365, for an end on 31 March."""
    result = settled(paid_on, "0.02", _CCNL, "3")

    assert interest(result, AccountKind.TFR_SETTLEMENT) == Decimal(due)


def test_the_term_of_the_tfr() -> None:
    """Thirty days, then two points over the official rate."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.late_tfr_interest is not None
    assert work.late_tfr_interest.within_days == 30
    assert work.late_tfr_interest.points == Decimal("0.02")
