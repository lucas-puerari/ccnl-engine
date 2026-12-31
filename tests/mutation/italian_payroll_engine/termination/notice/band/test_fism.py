"""FISM: the notice of an intermittent worker, of a death, in working days.

Annex 4 item 13: "qualora il lavoratore venga licenziato per giustificato motivo
soggettivo o oggettivo, ha diritto ad un periodo di preavviso retribuito di durata
pari al 10% della prestazione lavorativa effettuata nell'ultimo anno solare".  Level
VI: 1,659.55 / 139 x 13 / 12 = 12.934143 an hour.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.band.services import _band
from italian_payroll_engine.termination.notice.week.rules import week_issues
from tests.knowledge.italian_payroll_engine.fism_cases import school
from tests.mutation.italian_payroll_engine.termination.notice.test_worker import (
    _terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_ACT = date(2026, 3, 31)


def _end(
    cause: TerminationCause,
    worked: str | None = "400",
    *,
    just_cause: bool | None = False,
    hours: int | None = None,
    role: str = "lavoro_intermittente",
) -> PeriodResult:
    event = NoticeIndemnityEvent(
        _ACT, hours_worked_last_year=None if worked is None else Decimal(worked)
    )
    return school(
        event,
        roles=frozenset({role}),
        hours=hours,
        employment_period=EmploymentPeriod(
            date(2024, 1, 1), _ACT, cause, just_cause=just_cause
        ),
    )


def _notice(result: PeriodResult) -> list[tuple[str, Decimal | None]]:
    return [
        (d.reason_code, d.amount)
        for d in result.decisions
        if d.capability == "termination_notice"
        and d.reason_code in {"notice_indemnity_due", "notice_not_owed"}
    ]


@pytest.mark.parametrize(
    ("worked", "hours", "paid"),
    [("400", None, "517.37"), ("400", 16, "517.37"), ("0", None, "0.00")],
    ids=["full-time", "half-time", "never-called"],
)
def test_a_tenth_of_the_hours_worked(worked: str, hours: int | None, paid: str) -> None:
    """The hour is the same on half the hours of the week."""
    result = _end(_D, worked, hours=hours)

    assert _notice(result) == [("notice_indemnity_due", Decimal(paid))]


def test_the_inputs_of_the_amount() -> None:
    """The hours, their tenth and the hour with its 13th."""
    (due,) = (d for d in _end(_D).decisions if d.reason_code == "notice_indemnity_due")

    assert due.inputs["hours_worked_last_year"] == Decimal(400)
    assert due.inputs["notice_hours"] == Decimal(40)
    hourly = due.inputs["hourly_pay"]
    assert isinstance(hourly, Decimal)
    assert round(hourly, 6) == Decimal("12.934143")


def test_a_dismissal_for_just_cause() -> None:
    """The clause is of the giustificato motivo: nothing is owed."""
    assert _notice(_end(_D, just_cause=True)) == [("notice_not_owed", Decimal(0))]


@pytest.mark.parametrize("just_cause", [True, False])
def test_an_end_the_clause_does_not_measure(just_cause: bool) -> None:
    """A resignation: no guess in months of a worker paid by the hour."""
    result = _end(_R, just_cause=just_cause)
    (issue,) = (i for i in result.issues if i.code.startswith("notice_inter"))

    assert issue.code == "notice_intermittent_not_measured"
    assert issue.fact is None
    assert "that of a resignation is not computed" in issue.message
    assert _notice(result) == []


def test_the_hours_are_asked() -> None:
    """Unstated, they are a missing fact."""
    result = _end(_D, None)
    (issue,) = (i for i in result.issues if i.code.startswith("notice_inter"))

    assert (issue.code, issue.fact) == (
        "notice_intermittent_hours_unknown",
        "hours_worked_last_year",
    )
    assert "a share of the hours of the last year" in issue.message


def test_the_other_workers_keep_the_months() -> None:
    """Two months, whatever hours are stated."""
    assert _notice(_end(_D, role="other")) == [
        ("notice_indemnity_due", Decimal("3595.69"))
    ]


@pytest.mark.parametrize(
    ("ccnl_id", "level", "months"),
    [
        ("scuole-materne-fism", "VI", 2),
        ("scuole-materne-fism", "VII", 3),
        ("poste-italiane-k700", "D", 2),
    ],
)
def test_the_band_of_a_death(ccnl_id: str, level: str, months: int) -> None:
    """The two months of art. 90, else the band of the dismissal."""
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    terms = _terms(rules=work.notice, level=level, roles=frozenset())
    band = _band(NoticeIndemnityEvent(_ACT), terms, TerminationCause.DEATH)

    assert isinstance(band, tuple)
    assert band[0].months == months
    own = (ccnl_id, level) == ("scuole-materne-fism", "VI")
    assert (TerminationCause.DEATH in band[0].causes) is own


@pytest.mark.parametrize(
    ("working_days", "week", "assumed"),
    [(True, None, True), (True, 5, False), (False, None, False)],
)
def test_the_week_of_a_notice_in_working_days(
    working_days: bool, week: int | None, assumed: bool
) -> None:
    """The six-day week is assumed only when it counts and is not stated."""
    band = NoticeBand(levels=("D",), causes=(_D,), days=10, working_days=working_days)
    issues = week_issues(band, replace(_terms(), week_days=week))

    assert [i.code for i in issues] == ["notice_week_days_assumed"] * assumed
