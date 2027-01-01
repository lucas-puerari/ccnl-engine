"""The increments a worker matured before a renewal froze them.

FISM: the CCNL 2016-2018 stops every increment on 31 December 2015 and keeps the
amount matured; Logistica art. 17 has the staff of 1983 keep a maximum of its own.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.seniority.cohort.rules import (
    frozen_increments_issue,
    frozen_unstated,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_FISM, _LOGISTICA = "scuole-materne-fism", "logistica-trasporto-confetra"
_OLD, _LATE = date(2015, 12, 31), date(2016, 1, 1)
_LOCATION = SourceLocation(
    source_document=SourceDocument(
        document_id="ccnl-fism", title="CCNL FISM", kind=SourceKind.CNEL
    ),
    section="art. 17",
)


def _unstated(
    ccnl_id: str,
    hired: date | None,
    *,
    known: bool = True,
    earned: bool = False,
    category: WorkerCategory | None = WorkerCategory.IMPIEGATO,
) -> bool:
    fact = None
    if known:
        fact = SeniorityFact.since(hired or _OLD, SenioritySource.EMPLOYER_RECORDS)
    if earned and fact is not None:
        fact = SeniorityFact(
            fact.months,
            fact.as_of,
            fact.source,
            earned=EarnedIncrements(1, Decimal("30.00")),
        )
    request = SimpleNamespace(
        employment_period=None if hired is None else EmploymentPeriod(hired),
        seniority=fact,
    )
    return frozen_unstated(
        load_ccnl(ccnl_id).parameters.seniority_increments,
        cast("PeriodCalculationRequest", request),
        category,
    )


def test_who_was_in_service_on_the_day() -> None:
    """31 December 2015 is in, the day after is out."""
    assert _unstated(_FISM, _OLD)
    assert not _unstated(_FISM, _LATE)
    assert not _unstated(_FISM, None)
    assert _unstated(_FISM, _OLD, category=None)
    assert not _unstated(_FISM, _OLD, category=WorkerCategory.DIRIGENTE)
    assert not _unstated(_FISM, _OLD, earned=True)


def test_without_a_seniority() -> None:
    """FISM counts nothing else, so it asks; Logistica asks the seniority first."""
    old = date(1980, 1, 1)

    assert _unstated(_FISM, old, known=False)
    assert not _unstated(_LOGISTICA, old, known=False)
    assert _unstated(_LOGISTICA, old)


def test_the_question() -> None:
    """It names the fact to state."""
    issue = frozen_increments_issue("seniority", None, WorkerCategory.IMPIEGATO)

    assert issue.code == "frozen_increments_unknown"
    assert issue.message.startswith(
        "the worker was in service when the CCNL froze the increments already "
        "matured, which that staff keeps apart from what the later staff has: the "
        "amount shown is the one of the later staff; state the increments and "
        "their amount as the payslip prints them (SeniorityFact.earned)"
    )


def test_the_question_names_the_category_only_when_unknown() -> None:
    """A known category is left out of the question, an unknown one is asked."""
    known = frozen_increments_issue("seniority", None, WorkerCategory.IMPIEGATO)
    unknown = frozen_increments_issue("seniority", None, None)

    assert known.message.endswith("(SeniorityFact.earned)")
    assert unknown.message.endswith(
        "(SeniorityFact.earned), and the category (Employment.category)"
    )


def test_the_question_keeps_the_capability_and_the_source() -> None:
    """The issue concerns the capability asked and cites the source given."""
    issue = frozen_increments_issue("seniority", _LOCATION, WorkerCategory.IMPIEGATO)

    assert issue.capability == "seniority"
    assert issue.source is _LOCATION
