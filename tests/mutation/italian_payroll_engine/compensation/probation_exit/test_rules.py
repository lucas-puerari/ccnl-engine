"""The day an exit in probation is paid to, and the notice without the fact.

Autoscuole art. 5 c. 5: to the 15th for an end by the 15th, to the end of the
month after it; the longest probation is six months.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.probation_exit.rules import (
    first_day_after_maximum,
    owed_clause,
    paid_until,
    probation_unknown,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)

_WORK = load_ccnl("autoscuole-unasca").work_rules
assert _WORK is not None
_CLAUSE = _WORK.probation_exit
assert _CLAUSE is not None
_HIRED = date(2026, 1, 12)


@pytest.mark.parametrize("ended", [date(2026, 3, 10), date(2026, 3, 20)])
@pytest.mark.parametrize(
    "cause", [TerminationCause.RESIGNATION, TerminationCause.DISMISSAL]
)
def test_whole_month_clause(ended: date, cause: TerminationCause) -> None:
    """Art. 9 agricultural staff: either half of March ends on 31 March."""
    work = load_ccnl("impiegati-tecnici-agricoli").work_rules
    assert work is not None
    assert work.probation_exit is not None
    clause = work.probation_exit
    period = EmploymentPeriod(_HIRED, ended, cause, probation_until=date(2026, 6, 30))
    assert owed_clause(clause, period, ended, "6", WorkerCategory.IMPIEGATO) is clause
    assert paid_until(clause, period, ended, WorkerCategory.IMPIEGATO) == date(
        2026, 3, 31
    )


@pytest.mark.parametrize(
    ("ended", "until", "paid"),
    [
        (date(2026, 2, 1), date(2026, 4, 12), date(2026, 2, 15)),
        (date(2026, 2, 15), date(2026, 4, 12), date(2026, 2, 15)),
        (date(2026, 2, 16), date(2026, 4, 12), date(2026, 2, 28)),
        (date(2026, 3, 31), date(2026, 3, 31), date(2026, 3, 31)),
        (date(2026, 3, 31), date(2026, 3, 30), None),
        (date(2026, 3, 31), None, None),
    ],
    ids=["first", "fifteenth", "sixteenth", "last-day", "after-it", "unstated"],
)
def test_the_day_paid_to(ended: date, until: date | None, paid: date | None) -> None:
    """The 15th or the end of the month, within the probation alone."""
    period = EmploymentPeriod(_HIRED, ended, probation_until=until)
    assert paid_until(_CLAUSE, period, ended) == paid


def test_only_the_month_of_the_end_is_extended() -> None:
    """Not a CCNL without the clause, an employment not ended or not tracked."""
    ended = date(2026, 2, 10)
    period = EmploymentPeriod(_HIRED, ended, probation_until=date(2026, 4, 12))
    going_on = EmploymentPeriod(_HIRED, None, probation_until=date(2026, 4, 12))
    assert paid_until(None, period, ended) is None
    assert paid_until(_CLAUSE, None, ended) is None
    assert paid_until(_CLAUSE, going_on, date(2026, 1, 31)) is None


def test_an_exit_within_six_months_asks_for_the_probation() -> None:
    """11 July is the last day of the six months from 12 January."""
    ended = date(2026, 7, 11)
    issue = probation_unknown(_CLAUSE, EmploymentPeriod(_HIRED, ended), ended)
    assert issue is not None
    assert issue.code == "probation_exit_unknown"
    assert issue.capability == "base_salary"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "probation_until"
    assert issue.blocks is False
    assert issue.message == (
        "the CCNL pays an employment ended during the probation to the half "
        "or to the end of the month: the run pays the days employed; state "
        "EmploymentPeriod.probation_until if the worker was on probation"
    )


def test_no_notice_when_nothing_is_missing() -> None:
    """After six months, with the probation, without an end or the clause."""
    late, early = date(2026, 7, 12), date(2026, 2, 10)
    stated = EmploymentPeriod(_HIRED, early, probation_until=date(2026, 1, 31))
    assert probation_unknown(_CLAUSE, EmploymentPeriod(_HIRED, late), late) is None
    assert probation_unknown(_CLAUSE, stated, early) is None
    assert probation_unknown(_CLAUSE, EmploymentPeriod(_HIRED), early) is None
    assert probation_unknown(_CLAUSE, None, early) is None
    assert probation_unknown(None, EmploymentPeriod(_HIRED, early), early) is None


_LOGISTICA = load_ccnl("logistica-trasporto-confetra").work_rules
assert _LOGISTICA is not None
_NARROW = _LOGISTICA.probation_exit
assert _NARROW is not None
_OFFICE, _MANUAL = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO
_FIRED, _LEFT = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_APRIL = date(2026, 4, 12)


@pytest.mark.parametrize(
    ("ended", "cause", "level", "category", "owed"),
    [
        (date(2026, 2, 12), _FIRED, "3S", _OFFICE, True),
        (date(2026, 2, 11), _FIRED, "3S", _OFFICE, False),
        (date(2026, 2, 12), _LEFT, "3S", _OFFICE, False),
        (date(2026, 2, 12), None, "3S", _OFFICE, True),
        (date(2026, 2, 12), _FIRED, "3S", _MANUAL, False),
        (date(2026, 2, 12), _FIRED, "3S", None, True),
        (date(2026, 3, 11), _FIRED, "1", _OFFICE, False),
        (date(2026, 3, 12), _FIRED, "1", _OFFICE, True),
        (date(2026, 3, 11), _FIRED, "Q", WorkerCategory.QUADRO, False),
        (date(2026, 3, 12), _FIRED, "Q", WorkerCategory.QUADRO, True),
    ],
)
def test_the_exits_the_clause_pays(
    ended: date,
    cause: TerminationCause | None,
    level: str,
    category: WorkerCategory | None,
    owed: bool,
) -> None:
    """Logistica: an impiegato dismissed past the first month, or the second."""
    period = EmploymentPeriod(_HIRED, ended, cause, probation_until=_APRIL)
    found = owed_clause(_NARROW, period, ended, level, category)
    assert found is (_NARROW if owed else None)


def test_a_clause_without_limits_pays_every_exit() -> None:
    """Autoscuole: the first day too, a resignation, whatever the category."""
    left = EmploymentPeriod(_HIRED, _HIRED, _LEFT)
    assert owed_clause(_CLAUSE, left, _HIRED, "4", _MANUAL) is _CLAUSE
    assert owed_clause(None, left, _HIRED, "4", _MANUAL) is None
    assert owed_clause(_CLAUSE, None, _HIRED, "4", _MANUAL) is None
    assert owed_clause(_CLAUSE, left, date(2026, 1, 31), "4", _MANUAL) is None


@pytest.mark.parametrize(
    ("until", "category", "cause", "fact", "says"),
    [
        (None, None, None, "probation_until", "if the worker was on probation"),
        (_APRIL, None, None, "category", "; state Employment.category"),
        (_APRIL, _OFFICE, None, "ended_by", "; state EmploymentPeriod.ended_by"),
    ],
)
def test_a_missing_fact_pays_the_days_with_a_notice(
    until: date | None,
    category: WorkerCategory | None,
    cause: TerminationCause | None,
    fact: str,
    says: str,
) -> None:
    """One fact at a time, and no pay past the last day."""
    ended = date(2026, 3, 10)
    period = EmploymentPeriod(_HIRED, ended, cause, probation_until=until)
    issue = probation_unknown(_NARROW, period, ended, category)
    assert issue is not None
    assert issue.fact == fact
    assert issue.message.endswith(says)
    assert paid_until(_NARROW, period, ended, category) is None


def test_every_fact_stated_pays_without_a_notice() -> None:
    """To the 15th; past the probation neither pay nor notice."""
    ended = date(2026, 3, 10)
    period = EmploymentPeriod(_HIRED, ended, _FIRED, probation_until=_APRIL)
    assert paid_until(_NARROW, period, ended, _OFFICE) == date(2026, 3, 15)
    assert probation_unknown(_NARROW, period, ended, _OFFICE) is None

    late = date(2026, 4, 13)
    after = EmploymentPeriod(_HIRED, late, _FIRED, probation_until=_APRIL)
    assert paid_until(_NARROW, after, late, _OFFICE) is None
    assert probation_unknown(_NARROW, after, late, None) is None
    last = EmploymentPeriod(_HIRED, _APRIL, _FIRED, probation_until=_APRIL)
    assert probation_unknown(_NARROW, last, _APRIL, None) is not None


_GROUPS = _NARROW.model_copy(update={"roles": ("speciale",)})
_HOLDS, _NOT = frozenset({"speciale", "altro"}), frozenset({"altro"})


@pytest.mark.parametrize(
    ("category", "roles", "owed", "missing"),
    [
        (_MANUAL, _HOLDS, True, None),
        (None, _HOLDS, True, None),
        (_OFFICE, None, True, None),
        (_MANUAL, _NOT, False, None),
        (_MANUAL, None, True, "roles"),
        (None, None, True, "category"),
        (None, _NOT, True, "category"),
    ],
)
def test_a_role_beside_the_categories(
    category: WorkerCategory | None,
    roles: frozenset[str] | None,
    owed: bool,
    missing: str | None,
) -> None:
    """Chimica art. 2: the Gruppi 1 and 2, and the qualifiche speciali of the 3."""
    ended = date(2026, 3, 12)
    period = EmploymentPeriod(_HIRED, ended, probation_until=_APRIL, ended_by=_FIRED)
    found = owed_clause(_GROUPS, period, ended, "3S", category, roles)
    assert (found is _GROUPS) is owed
    issue = probation_unknown(found, period, ended, category, roles)
    assert (None if issue is None else issue.fact) == missing
    paid = paid_until(found, period, ended, category, roles)
    assert paid == (date(2026, 3, 15) if owed and missing is None else None)


def test_level_maximum_in_days() -> None:
    """Use exactly thirty days including hire, not one calendar month."""
    assert _CLAUSE is not None
    clause = _CLAUSE.model_copy(
        update={"longest_months": 3, "longest_days_by_level": {"U": 30}}
    )
    hired = date(2026, 2, 1)
    assert first_day_after_maximum(clause, hired, "U") == date(2026, 3, 3)
    assert first_day_after_maximum(clause, hired, "V") == date(2026, 5, 1)
    for day, unknown in ((2, True), (3, False)):
        ended = date(2026, 3, day)
        worker = EmploymentPeriod(hired, ended, TerminationCause.DISMISSAL)
        assert (
            probation_unknown(clause, worker, ended, level="U") is not None
        ) == unknown


@pytest.mark.parametrize(
    ("category", "roles", "last", "limit", "code"),
    [
        (
            None,
            frozenset(),
            date(2026, 3, 10),
            date(2026, 3, 3),
            "probation_duties_unknown",
        ),
        (
            _OFFICE,
            frozenset({"technical"}),
            date(2026, 3, 10),
            date(2026, 5, 1),
            "probation_exit_unknown",
        ),
        (
            WorkerCategory.OPERAIO,
            frozenset({"technical"}),
            date(2026, 3, 10),
            date(2026, 3, 3),
            None,
        ),
        (_OFFICE, None, date(2026, 5, 1), date(2026, 3, 3), None),
    ],
)
def test_category_and_role_maxima(
    category: WorkerCategory | None,
    roles: frozenset[str] | None,
    last: date,
    limit: date,
    code: str | None,
) -> None:
    """The manual limit wins; when duties are unstated the short limit warns."""
    assert _CLAUSE is not None
    clause = _CLAUSE.model_copy(
        update={
            "longest_months": 3,
            "longest_days_by_level": {"U": 30},
            "longest_days_by_category": {WorkerCategory.OPERAIO: 30},
            "longest_months_roles_by_level": {"U": ("technical",)},
        }
    )
    hired = date(2026, 2, 1)
    assert first_day_after_maximum(clause, hired, "U", category, roles) == limit
    period = EmploymentPeriod(hired, last, TerminationCause.DISMISSAL)
    issue = probation_unknown(clause, period, last, category, roles, level="U")
    assert (None if issue is None else issue.code) == code
