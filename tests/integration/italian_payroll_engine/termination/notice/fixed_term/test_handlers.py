"""The end of a fixed-term contract before its term: checks, facts and nil cases."""

from __future__ import annotations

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
    PeriodResult,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent, TerminationTFREvent
from italian_payroll_engine.inputs import (
    DismissalGround,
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
    term: date | None = _TERM,
    tfr: tuple[TerminationTFREvent, ...] = (),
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
            facts=PeriodFacts(events=(NoticeIndemnityEvent(received), *tfr)),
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


def _issue(result: PeriodResult, code: str) -> tuple[str | None, str]:
    (issue,) = (i for i in result.issues if i.code == code)
    return issue.fact, issue.message


@pytest.mark.parametrize(
    ("period", "received", "month", "field", "message"),
    [
        (
            EmploymentPeriod(_HIRED),
            _ENDED,
            8,
            "Employment.employment_period",
            "NoticeIndemnityEvent needs Employment.employment_period.ended_on",
        ),
        (
            _dismissal(),
            date(2026, 7, 20),
            7,
            "NoticeIndemnityEvent",
            (
                "NoticeIndemnityEvent must be passed to the run of the month of "
                "the last day of the employment, August 2026"
            ),
        ),
        (
            _dismissal(),
            date(2026, 8, 16),
            8,
            "NoticeIndemnityEvent.received_on",
            "NoticeIndemnityEvent.received_on must not follow the last day",
        ),
    ],
    ids=["no-end", "other-month", "act-after-end"],
)
def test_the_act_is_checked_against_the_end(
    period: EmploymentPeriod, received: date, month: int, field: str, message: str
) -> None:
    """The run of the month of the last day, an act on or before it."""
    with pytest.raises(InvalidInputError) as raised:
        _run(period, received=received, month=month)

    assert (raised.value.field, raised.value.feature) == (field, "termination_notice")
    assert str(raised.value).startswith(message)


def test_an_unstated_term_is_a_missing_fact() -> None:
    """The pay left cannot be determined without the agreed term."""
    result = _run(_dismissal(), term=None)

    assert _issue(result, "fixed_term_end_term_unknown") == (
        "term_ends_on",
        (
            "the pay left to the term of a fixed-term contract ended early "
            "runs to the agreed term (FixedTerm.term_ends_on), which is not "
            "stated"
        ),
    )


def test_an_unstated_cause_is_a_missing_fact() -> None:
    """Who owes depends on how the contract ends."""
    period = EmploymentPeriod(_HIRED, _ENDED)

    assert _issue(_run(period), "fixed_term_end_cause_unknown") == (
        "ended_by",
        (
            "the pay left to the term of a fixed-term contract depends on how "
            "it ends (EmploymentPeriod.ended_by), which is not stated"
        ),
    )


def test_an_unstated_just_cause_is_a_missing_fact() -> None:
    """A dismissal owes according to its just cause."""
    result = _run(_dismissal(None))

    assert _issue(result, "fixed_term_end_just_cause_unknown") == (
        "just_cause",
        (
            "a dismissal before the term owes the pay left to it according to "
            "its just cause (EmploymentPeriod.just_cause), which is not stated"
        ),
    )


def test_an_end_on_the_term_owes_nothing() -> None:
    """No pay is left to a term already reached."""
    result = _run(_dismissal(), term=_ENDED)

    assert _reasons(result) == [("fixed_term_ended_at_term", Decimal(0))]


def test_a_dismissal_in_probation_owes_nothing() -> None:
    """Art. 2096 c.c.: a withdrawal within the probation is free."""
    result = _run(_dismissal(probation_until=_ENDED))

    assert _reasons(result) == [("fixed_term_end_in_probation", Decimal(0))]


def test_a_resignation_for_just_cause_owes_nothing() -> None:
    """The worker who leaves is not paid the pay left, and owes none."""
    period = EmploymentPeriod(_HIRED, _ENDED, TerminationCause.RESIGNATION, True)

    assert _reasons(_run(period)) == [("fixed_term_end_not_owed", Decimal(0))]


def test_the_indemnity_is_taxed_apart_without_tfr() -> None:
    """In the INPS base, out of the TFR base, taxed at the TFR rate."""
    result = _run(_dismissal())

    (item,) = (i for i in result.pay_items if i.kind == "fixed_term_indemnity_item")
    assert item.amount == Decimal("2967.46")
    assert any(i.code == "notice_indemnity_tax_rate_unknown" for i in result.issues)


def test_the_indemnity_records_how_it_is_computed() -> None:
    """The months left, the monthly pay with the extra months, the share."""
    result = _run(_dismissal())

    (due,) = (
        d for d in result.decisions if d.reason_code == "fixed_term_end_indemnity_due"
    )
    assert due.rule == "ccnl/turismo-federalberghi:work_rules.notice.fixed_term_end"
    assert due.capability == "termination_notice"
    assert dict(due.inputs) == {
        "received_on": "2026-08-15",
        "ended_on": "2026-08-15",
        "term_ends_on": "2026-09-30",
        "cause": "dismissal",
        "just_cause": "false",
        "months_left": Decimal("1.5"),
        "monthly_pay": Decimal("1978.305"),
        "share": Decimal(1),
    }
    assert due.amount == Decimal("2967.46")


def test_a_dismissal_records_its_ground() -> None:
    """The ground of the dismissal, when stated, is among the inputs."""
    result = _run(_dismissal(True, dismissal_ground=DismissalGround.CLOSURE))

    (nil,) = (d for d in result.decisions if d.reason_code == "fixed_term_end_not_owed")
    assert nil.inputs["dismissal_ground"] == "closure"


def test_the_indemnity_is_taxed_at_the_tfr_rate_stated() -> None:
    """Art. 19 c. 2 TUIR: the rate of the TFR, on the indemnity less its INPS."""
    tfr = (TerminationTFREvent(_ENDED, Decimal("1000.00"), Decimal("0.23")),)
    result = _run(_dismissal(), tfr=tfr)

    (taxed,) = (d for d in result.decisions if d.reason_code == "taxed_at_tfr_rate")
    assert taxed.inputs["indemnity"] == Decimal("2967.46")
    inps = taxed.inputs["employee_inps"]
    assert isinstance(inps, Decimal)
    assert taxed.inputs["taxable"] == Decimal("2967.46") - inps
    (tax,) = (
        e
        for e in result.ledger_entries
        if e.pay_item_kind == "fixed_term_indemnity_item"
        and e.account.value == "separate_tax"
    )
    assert tax.amount == taxed.amount
    assert tax.policy_decision_id == "it/earning/fixed_term_indemnity"
