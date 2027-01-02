"""The notice of a passage of level: when it is given and what it says.

Federmeccanica p. 68: an impiegato at D1 for 18 months passes to D2, an
operaio after 36.  Run of June 2026: 18 months from 31 December 2024 end on
30 June 2026; D2 pays 1,979.37 - 1,784.94 = 194.43 more.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest

from italian_payroll_engine.agreement.models import CCNL
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.models import LevelPassage
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.passage.rules import (
    hire_date_notice,
    passage_issues,
)
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import (
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("metalmeccanico-federmeccanica")
_HIRED = date(2024, 12, 31)
_IMPIEGATO = WorkerCategory.IMPIEGATO


def _context(
    ccnl: CCNL = _CCNL,
    category: WorkerCategory | None = _IMPIEGATO,
    period: EmploymentPeriod | None = None,
    **facts: Any,  # noqa: ANN401
) -> RunContext:
    request = {
        "level_started_on": None,
        "seniority": None,
        "contract_type": Permanent(),
        "employment_period": period,
        "employer": SimpleNamespace(subsector=None),
        **facts,
    }
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(**request),
            worker_category=category,
            contract=SimpleNamespace(
                ccnl=ccnl,
                level=ccnl.level_by_code("D1"),
                tctx=SimpleNamespace(competence=date(2026, 6, 1)),
            ),
        ),
    )


def test_the_notice() -> None:
    """What the CCNL sets, from when it is counted, the amount and what to do."""
    (issue,) = passage_issues(_context(period=EmploymentPeriod(_HIRED)))

    assert (issue.code, issue.capability) == ("level_passage_reached", "base_salary")
    assert issue.message == (
        "the CCNL moves the impiegato category from level D1 to level D2 after "
        "18 months; it is of the workers without a company agreement that says "
        "otherwise: the run does not know who meets this condition, so the "
        "notice also reaches who does not. Counted from the hire, 2024-12-31, "
        "they end on 2026-06-30. "
        "The minimo of D2 is 194.43 a month higher at full time, and the "
        "amounts shown keep D1: state the new level when the passage is due, or "
        "Employment.level_started_on when the worker entered the level later"
    )
    assert issue.status is CalculationStatus.FINAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.blocks is False
    assert issue.source is not None
    assert issue.source.page == "68"


def _ended(day: date) -> EmploymentPeriod:
    return EmploymentPeriod(_HIRED, day, TerminationCause.RESIGNATION)


@pytest.mark.parametrize(
    ("context", "count"),
    [
        (_context(period=EmploymentPeriod(date(2025, 1, 1))), 0),
        (_context(), 0),
        (_context(period=_ended(date(2026, 6, 29))), 0),
        (_context(period=_ended(date(2026, 6, 30))), 1),
        (_context(category=WorkerCategory.OPERAIO, period=EmploymentPeriod(_HIRED)), 0),
        (_context(category=None, period=EmploymentPeriod(_HIRED)), 1),
        (_context(category=None, period=EmploymentPeriod(date(2020, 1, 1))), 2),
        (
            _context(
                period=EmploymentPeriod(_HIRED), level_started_on=date(2025, 6, 1)
            ),
            0,
        ),
        (
            _context(
                period=EmploymentPeriod(_HIRED),
                contract_type=Apprentice(20),
            ),
            0,
        ),
        (
            _context(
                seniority=SeniorityFact(
                    18, date(2026, 6, 1), SenioritySource.EMPLOYER_RECORDS
                )
            ),
            1,
        ),
    ],
    ids=[
        "a-day-short",
        "start-unknown",
        "left-before",
        "left-on-the-day",
        "operaio-36-months",
        "category-unknown",
        "category-unknown-both",
        "at-the-level-later",
        "apprentice",
        "seniority-alone",
    ],
)
def test_when_it_is_given(context: RunContext, count: int) -> None:
    """From the month the months end in, for the category and the level."""
    assert len(passage_issues(context)) == count


def _with(passage: LevelPassage) -> CCNL:
    levels = tuple(
        lv.model_copy(update={"passages": (passage,)}) if lv.code == "D1" else lv
        for lv in _CCNL.levels
    )
    return _CCNL.model_copy(update={"levels": levels})


def test_a_passage_of_every_category_on_the_months_alone() -> None:
    """Without a category or a condition the words name none; a stated start."""
    first = _CCNL.level_by_code("D1").passages[0]
    ccnl = _with(
        first.model_copy(
            update={"category": None, "condition": None, "after_months": 6}
        )
    )

    (issue,) = passage_issues(_context(ccnl, level_started_on=date(2025, 12, 1)))

    assert issue.message.startswith(
        "the CCNL moves a worker from level D1 to level D2 after 6 months. "
        "Counted from the start at the level, 2025-12-01, they end on 2026-06-01."
    )


@pytest.mark.parametrize(
    ("stated", "category", "count"),
    [
        ("odontotecnica", _IMPIEGATO, 1),
        ("restauro", None, 1),
        ("orafi", _IMPIEGATO, 0),
        (None, _IMPIEGATO, 0),
        ("odontotecnica", WorkerCategory.OPERAIO, 0),
    ],
    ids=["first", "second-category-unknown", "another", "unstated", "operaio"],
)
def test_a_passage_of_some_sub_sectors(
    stated: str | None, category: WorkerCategory | None, count: int
) -> None:
    """Only for an employer of one of them, and still by category."""
    first = _CCNL.level_by_code("D1").passages[1]
    ccnl = _with(first.model_copy(update={"subsectors": ("odontotecnica", "restauro")}))
    context = _context(
        ccnl,
        category,
        EmploymentPeriod(_HIRED),
        employer=SimpleNamespace(subsector=stated),
    )

    assert len(passage_issues(context)) == count


@pytest.mark.parametrize("to", ["D1", "Z9"])
def test_a_passage_goes_to_a_higher_level(to: str) -> None:
    """The same level and an unknown one are refused."""
    data = _CCNL.model_dump(mode="json")
    data["levels"][0]["passages"][0]["to"] = to

    with pytest.raises(ValueError, match="level D1 has a passage to no higher level"):
        CCNL.model_validate(data)


def _closed_from(day: date) -> CCNL:
    first = _CCNL.level_by_code("D1").passages[0]
    return _with(
        first.model_copy(
            update={
                "category": None,
                "after_months": None,
                "from_day": day,
                "condition": "who do simple work",
            }
        )
    )


def test_a_level_closed_from_a_day() -> None:
    """Without a known start; 194.43 more at D2, and the level stays."""
    (issue,) = passage_issues(_context(_closed_from(date(2026, 6, 30))))

    assert (issue.code, issue.capability) == ("level_closed", "base_salary")
    assert issue.message == (
        "the CCNL closes level D1 from 2026-06-30 to the workers who do simple "
        "work, who belong to level D2. The minimo of D2 is 194.43 a month higher "
        "at full time, and the amounts shown keep D1: state level D2 for such a "
        "worker"
    )
    assert issue.status is CalculationStatus.FINAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.blocks is False
    assert issue.source is not None


@pytest.mark.parametrize(
    "context",
    [
        pytest.param(_context(_closed_from(date(2026, 7, 1))), id="not-yet"),
        pytest.param(
            _context(_closed_from(date(2020, 1, 1)), contract_type=Apprentice(3)),
            id="apprentice",
        ),
    ],
)
def test_a_level_still_open(context: RunContext) -> None:
    """After the run, and for an apprentice, whose level is the final one."""
    assert passage_issues(context) == ()


def test_a_passage_of_another_category_does_not_stop_the_next() -> None:
    """An operaio passes the clause of the impiegati and meets the closure."""
    first = _CCNL.level_by_code("D1").passages[0]
    ccnl = _closed_from(date(2020, 1, 1))
    closed = ccnl.level_by_code("D1").passages
    levels = tuple(
        lv.model_copy(update={"passages": (first, *closed)}) if lv.code == "D1" else lv
        for lv in ccnl.levels
    )
    both = ccnl.model_copy(update={"levels": levels})
    context = _context(
        both, category=WorkerCategory.OPERAIO, period=EmploymentPeriod(_HIRED)
    )

    assert [i.code for i in passage_issues(context)] == ["level_closed"]


@pytest.mark.parametrize(
    ("months", "day"),
    [pytest.param(None, None, id="neither"), pytest.param(18, "2026-01-01", id="both")],
)
def test_a_passage_has_one_time(months: int | None, day: str | None) -> None:
    """After some months or from a day, never both nor none."""
    data = _CCNL.level_by_code("D1").passages[0].model_dump(mode="json")
    data |= {"after_months": months, "from_day": day}

    with pytest.raises(
        ValueError, match="Value error, a passage is after some months or from a day"
    ):
        LevelPassage.model_validate(data)


def _pharmacist(
    level: str = "1", contract: object = None, hired: date | None = None
) -> RunContext:
    ccnl = load_ccnl("farmacie-private-h121")
    period = None if hired is None else EmploymentPeriod(hired)
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                contract_type=contract or Permanent(), employment_period=period
            ),
            contract=SimpleNamespace(level=ccnl.level_by_code(level)),
        ),
    )


def test_the_notice_that_asks_for_the_hire_date() -> None:
    """Farmacie art. 3: level 1 is paid, and the passage to Q3 is not read."""
    (issue,) = hire_date_notice(_pharmacist())

    assert issue.code == "level_passage_hire_date_unknown"
    assert issue.capability == "base_salary"
    assert issue.message == (
        "the CCNL moves a worker from level 1 to level Q3 after 24 months of "
        "service, and the hire date is not stated: the run pays level 1; state "
        "Employment.employment_period, or the new level when the months are past"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert (issue.fact, issue.cause) == ("employment_period", IssueCause.FACT)
    assert issue.blocks is False


@pytest.mark.parametrize(
    "context",
    [
        _pharmacist(hired=date(2026, 1, 1)),
        _pharmacist(level="2"),
        _pharmacist(contract=Apprentice(3)),
    ],
    ids=["hire-date-stated", "no-passage", "apprentice"],
)
def test_when_the_hire_date_is_not_asked_for(context: RunContext) -> None:
    """With the date, at a level without a passage, and for an apprentice."""
    assert hire_date_notice(context) == ()
