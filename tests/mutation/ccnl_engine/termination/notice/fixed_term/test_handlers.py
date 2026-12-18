"""The end of a fixed-term contract before its term: checks, facts and nil cases."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.events import NoticeIndemnityEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 6, 1)
_ENDED = date(2026, 8, 15)
_TERM = date(2026, 9, 30)


def _run(
    period: EmploymentPeriod,
    *,
    received: date = _ENDED,
    month: int = 8,
    term: date = _TERM,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=FixedTerm(
                    renewals=0,
                    naspi_exclusion=NaspiExclusion.SEASONAL,
                    term_ends_on=term,
                ),
                employment_period=period,
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(received),)),
        )
    )


def _dismissal(just_cause: bool | None = False, **extra: object) -> EmploymentPeriod:
    return EmploymentPeriod(
        _HIRED,
        _ENDED,
        TerminationCause.DISMISSAL,
        just_cause,
        **extra,  # type: ignore[arg-type]
    )


def _reasons(result: PeriodResult) -> list[tuple[str, Decimal | None]]:
    return [
        (d.reason_code, d.amount)
        for d in result.decisions
        if d.reason_code.startswith("fixed_term_end")
        or d.reason_code == "fixed_term_ended_at_term"
    ]


def _issue(result: PeriodResult, code: str) -> str | None:
    (issue,) = (i for i in result.issues if i.code == code)
    return issue.fact


@pytest.mark.parametrize(
    ("period", "received", "month", "field"),
    [
        (EmploymentPeriod(_HIRED), _ENDED, 8, "Employment.employment_period"),
        (_dismissal(), date(2026, 7, 20), 7, "NoticeIndemnityEvent"),
        (_dismissal(), date(2026, 8, 16), 8, "NoticeIndemnityEvent.received_on"),
    ],
    ids=["no-end", "other-month", "act-after-end"],
)
def test_the_act_is_checked_against_the_end(
    period: EmploymentPeriod, received: date, month: int, field: str
) -> None:
    """The run of the month of the last day, an act on or before it."""
    with pytest.raises(InvalidInputError) as raised:
        _run(period, received=received, month=month)

    assert raised.value.field == field


def test_an_unstated_cause_is_a_missing_fact() -> None:
    """Who owes depends on how the contract ends."""
    period = EmploymentPeriod(_HIRED, _ENDED)

    assert _issue(_run(period), "fixed_term_end_cause_unknown") == "ended_by"


def test_an_unstated_just_cause_is_a_missing_fact() -> None:
    """A dismissal owes according to its just cause."""
    result = _run(_dismissal(None))

    assert _issue(result, "fixed_term_end_just_cause_unknown") == "just_cause"


def test_an_end_on_the_term_owes_nothing() -> None:
    """No pay is left to a term already reached."""
    result = _run(_dismissal(), term=_ENDED)

    assert _reasons(result) == [("fixed_term_ended_at_term", Decimal(0))]


def test_a_dismissal_in_probation_owes_nothing() -> None:
    """Art. 2096 c.c.: a withdrawal within the probation is free."""
    result = _run(_dismissal(probation_until=_ENDED))

    assert _reasons(result) == [("fixed_term_end_in_probation", Decimal(0))]


def test_a_resignation_owes_nothing() -> None:
    """The worker who leaves is not paid the pay left."""
    period = EmploymentPeriod(_HIRED, _ENDED, TerminationCause.RESIGNATION, False)

    assert _reasons(_run(period)) == [("fixed_term_end_not_owed", Decimal(0))]


def test_the_indemnity_is_taxed_apart_without_tfr() -> None:
    """In the INPS base, out of the TFR base, taxed at the TFR rate."""
    result = _run(_dismissal())

    (item,) = (i for i in result.pay_items if i.kind == "fixed_term_indemnity_item")
    assert item.amount == Decimal("2967.46")
    assert any(i.code == "notice_indemnity_tax_rate_unknown" for i in result.issues)
