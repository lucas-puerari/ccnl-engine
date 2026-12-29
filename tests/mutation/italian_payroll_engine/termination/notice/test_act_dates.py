"""Bands by the day the act is received: Pulizia artigianato art. 50.

"La modifica inerente al periodo di preavviso [...] troverà applicazione per
i licenziamenti e le dimissioni effettuate a decorrere dal 1° febbraio 2026."
"""

from datetime import date
from decimal import Decimal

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
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.band.rules import in_force

_CCNL = "pulizia-artigianato-confartigianato"
_HIRED = date(2024, 1, 1)
_D = TerminationCause.DISMISSAL


def _notice(
    level: str, category: WorkerCategory | None, received: date
) -> tuple[Decimal | None, str | None, list[str]]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(received.year, received.month),
            payment_date=date(received.year, received.month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, received, _D, False),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(
                events=(NoticeIndemnityEvent(received),),
                ordinary_hours_worked=ContributableHours(Decimal(40)),
            ),
        )
    )
    due = [d for d in result.decisions if d.reason_code == "notice_indemnity_due"]
    codes = [i.code for i in result.issues if i.code.startswith("notice_")]
    if not due:
        return None, None, codes
    return due[0].amount, str(due[0].inputs["notice_days"]), codes


@pytest.mark.census("pulizia-artigianato-confartigianato")
@pytest.mark.parametrize(
    ("received", "amount", "days"),
    [
        (date(2026, 1, 20), Decimal("304.07"), "6"),
        (date(2026, 1, 31), Decimal("304.07"), "6"),
        (date(2026, 2, 2), Decimal("608.14"), "12"),
    ],
)
def test_the_operai_days_double_for_acts_from_february_2026(
    received: date, amount: Decimal, days: str
) -> None:
    """Level 5, two years of service: 6 days to 31 January, 12 after.

    The indennità speciale is paid on twelve months, the rest on 13:
    ((1304.97 + 17.04) * 13 + 88.17 * 12) / 12 = 1520.3475 a month;
    * 6 / 30 = 304.07, * 12 / 30 = 608.14.
    """
    assert _notice("5", None, received)[:2] == (amount, days)


@pytest.mark.parametrize(
    ("category", "amount", "days"),
    [
        (WorkerCategory.OPERAIO, Decimal("629.72"), "12"),
        (WorkerCategory.IMPIEGATO, Decimal("1574.31"), "28"),
    ],
)
def test_level_4_follows_the_category(
    category: WorkerCategory, amount: Decimal, days: str
) -> None:
    """An impiegato d'ordine of level 4 has one month from the 16th.

    ((1348.10 + 18.59) * 13 + 93.73 * 12) / 12 = 1574.31; * 12 / 30 = 629.72.
    """
    assert _notice("4", category, date(2026, 2, 2))[:2] == (amount, days)


def test_level_4_without_the_category_asks_it() -> None:
    """Level 4 holds both: the category is asked."""
    assert _notice("4", None, date(2026, 2, 2)) == (
        None,
        None,
        ["notice_category_unknown"],
    )


def test_level_3s_takes_the_months_of_art_49() -> None:
    """3S, up to 5 years: 1 1/2 months from 16 February, to 31 March.

    ((1476.67 + 23.76) * 13 + 109.86 * 12) / 12 = 1735.3258; * 1.5 = 2602.99.
    """
    assert _notice("3S", None, date(2026, 2, 2))[:2] == (Decimal("2602.99"), "43")


def test_the_bundled_ladders_split_by_the_act_date() -> None:
    """The operai ladder of level 6 has a band before and after February."""
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    assert rules.notice is not None
    days = [
        band.days
        for received in (date(2026, 1, 31), date(2026, 2, 1))
        if (
            band := rules.notice.band(
                "6", _D, 130, WorkerCategory.OPERAIO, received_on=received
            )
        )
    ]

    assert days == [10, 20]


_WINDOW = NoticeBand(
    levels=("1",),
    causes=(_D,),
    days=6,
    acts_from=date(2026, 2, 1),
    acts_until=date(2026, 2, 28),
)


@pytest.mark.parametrize(
    ("received", "expected"),
    [
        (None, False),
        (date(2026, 1, 31), False),
        (date(2026, 2, 1), True),
        (date(2026, 2, 28), True),
        (date(2026, 3, 1), False),
    ],
)
def test_a_band_of_some_acts_needs_a_day_within_them(
    received: date | None, *, expected: bool
) -> None:
    """Both ends are inclusive; an unknown day matches no window."""
    assert in_force(_WINDOW, received) is expected


def test_a_band_of_any_act_is_always_in_force() -> None:
    """No window: any day, or none."""
    assert in_force(NoticeBand(levels=("1",), causes=(_D,), days=6), None)
