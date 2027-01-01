"""The seniority of a run: required, missing, and the reason it records."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    Permanent,
)
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.seniority.inputs import (
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.seniority.services import (
    FACT,
    INCREMENTS_APPLIED,
    NOT_APPLICABLE_BY_CONTRACT,
    REASONS,
    REQUIRED_FACT_MISSING,
    ZERO_CONFIRMED,
    RunSeniority,
    seniority_months_at,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_FACT = SeniorityFact(30, date(2026, 6, 1), SenioritySource.PAYSLIP)
_ZERO = Decimal("0.00")


def _run(
    *,
    fact: SeniorityFact | None = _FACT,
    increments: bool = True,
    gated: tuple[str, ...] = (),
    amount: Decimal = _ZERO,
) -> RunSeniority:
    return RunSeniority(
        fact=fact,
        months=None if fact is None else fact.months,
        increments=increments,
        gated=gated,
        amount=amount,
        source=None,
    )


@pytest.mark.parametrize(
    ("run", "reason"),
    [
        (_run(fact=None), REQUIRED_FACT_MISSING),
        (_run(fact=None, increments=False, gated=("PREMIO",)), REQUIRED_FACT_MISSING),
        (_run(fact=None, increments=False), NOT_APPLICABLE_BY_CONTRACT),
        (_run(increments=False, gated=("PREMIO",)), NOT_APPLICABLE_BY_CONTRACT),
        (_run(), ZERO_CONFIRMED),
        (_run(amount=Decimal("56.66")), INCREMENTS_APPLIED),
    ],
    ids=[
        "unknown-with-increments",
        "unknown-with-gated-allowance",
        "unknown-without-either",
        "known-gated-allowance-only",
        "known-zero",
        "known-increments",
    ],
)
def test_reason(run: RunSeniority, reason: str) -> None:
    """Every run records one of the four reasons."""
    assert run.reason == reason
    assert run.reason in REASONS


def test_missing_fact_issue_names_the_public_field() -> None:
    """The issue is incomplete and names ``seniority`` and the allowances."""
    issue = _run(fact=None, gated=("PREMIO_5YR",)).issue()

    assert issue is not None
    assert issue.fact == FACT == "seniority"
    assert issue.code == "seniority_unknown"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert "PREMIO_5YR" in issue.message


@pytest.mark.parametrize(
    "run",
    [_run(), _run(fact=None, increments=False)],
    ids=["known", "not-required"],
)
def test_no_issue_when_the_fact_is_not_missing(run: RunSeniority) -> None:
    """A known or unneeded seniority raises no issue."""
    assert run.issue() is None


def test_months_at_run() -> None:
    """The fact is aged to the competence date; unknown stays unknown."""
    assert seniority_months_at(_FACT, date(2026, 7, 1)) == 31
    assert seniority_months_at(None, date(2026, 7, 1)) is None


_LOCATION = SourceLocation(
    source_document=SourceDocument(
        document_id="ccnl-test", title="CCNL test", kind=SourceKind.CNEL
    ),
    section="art. 1",
)


def _cited(
    *,
    fact: SeniorityFact | None = _FACT,
    months: int | None = 30,
    gated: tuple[str, ...] = (),
    apprenticeship_missing: bool = False,
    assessment_missing: bool = False,
    frozen_missing: bool = False,
    category: WorkerCategory | None = None,
) -> RunSeniority:
    return RunSeniority(
        fact=fact,
        months=months,
        increments=True,
        gated=gated,
        amount=_ZERO,
        source=_LOCATION,
        apprenticeship_missing=apprenticeship_missing,
        assessment_missing=assessment_missing,
        frozen_missing=frozen_missing,
        category=category,
    )


def test_a_missing_fact_names_the_allowances_and_the_capability() -> None:
    """Unknown seniority with two gated allowances: both named, in order."""
    issue = _cited(fact=None, months=None, gated=("PREMIO_5", "PREMIO_10")).issue()

    assert issue is not None
    assert issue.code == "seniority_unknown"
    assert issue.capability == "seniority"
    assert issue.source is _LOCATION
    assert "(gated: PREMIO_5, PREMIO_10)" in issue.message


def test_an_unstated_apprenticeship_is_a_provisional_notice() -> None:
    """The apprenticeship duration unknown: a notice, provisional, not blocking."""
    issue = _cited(apprenticeship_missing=True).issue()

    assert issue is not None
    assert issue.code == "apprenticeship_duration_unknown"
    assert issue.capability == "seniority"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is False
    assert issue.source is _LOCATION
    assert issue.fact == "apprenticeship_months"


def test_an_unconfirmed_step_is_a_provisional_notice() -> None:
    """The salary step assumes an assessment: a provisional notice, not blocking."""
    issue = _cited(assessment_missing=True).issue()

    assert issue is not None
    assert issue.code == "step_assessment_assumed"
    assert issue.capability == "seniority"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is False
    assert issue.source is _LOCATION
    assert issue.fact == "step_months_adjustment"


def test_frozen_increments_issue_keeps_the_capability_source_and_category() -> None:
    """A known category of the frozen cohort is not asked again."""
    issue = _cited(
        fact=None, months=None, frozen_missing=True, category=WorkerCategory.IMPIEGATO
    ).issue()

    assert issue is not None
    assert issue.code == "frozen_increments_unknown"
    assert issue.capability == "seniority"
    assert issue.source is _LOCATION
    assert issue.message.endswith("(SeniorityFact.earned)")


def test_a_service_ending_after_the_mid_month_day_counts_no_month() -> None:
    """Service from 20 July 2026, the run of July with 15 days mid-month.

    The month is not complete on 15 July, and the service starts within the
    month: zero months, not one.
    """
    fact = SeniorityFact.since(date(2026, 7, 20), SenioritySource.EMPLOYER_RECORDS)

    assert seniority_months_at(fact, date(2026, 7, 1), 15) == 0


_COMMERCIO = "commercio-confcommercio"


def test_the_decision_records_the_inputs_it_was_taken_from() -> None:
    """Commercio level 4, 30 months at 1 June 2026, the run of June.

    The decision carries the months, the date they were stated on, their
    source, the months of the run (30: no month completes before 27 June),
    no apprenticeship, the increments that apply and no gated allowance.
    """
    fact = SeniorityFact(30, date(2026, 6, 1), SenioritySource.EMPLOYER_RECORDS)
    result = regular_period(
        employment=Employment(
            ccnl_id=_COMMERCIO,
            level_code="4",
            contract_type=Permanent(),
            seniority=fact,
            employment_period=EmploymentPeriod(date(2019, 1, 1)),
        ),
        month=6,
    )

    (decision,) = [d for d in result.decisions if d.capability == "seniority"]
    assert dict(decision.inputs) == {
        "months": "30",
        "as_of": "2026-06-01",
        "source": "employer_records",
        "months_at_run": "30",
        "apprenticeship_months": "none",
        "increments_apply": "true",
        "gated_allowances": "none",
    }
    ruleset = load_ccnl(_COMMERCIO).ruleset
    assert ruleset is not None
    assert decision.rule_version == ruleset.version
    assert decision.source is not None


def test_the_decision_records_a_stated_apprenticeship() -> None:
    """A past apprenticeship of 12 months stated is recorded as 12."""
    fact = SeniorityFact(
        30,
        date(2026, 6, 1),
        SenioritySource.EMPLOYER_RECORDS,
        apprenticeship_months=12,
    )
    result = regular_period(
        employment=Employment(
            ccnl_id=_COMMERCIO,
            level_code="4",
            contract_type=Permanent(),
            seniority=fact,
            employment_period=EmploymentPeriod(date(2019, 1, 1)),
        ),
        month=6,
    )

    (decision,) = [d for d in result.decisions if d.capability == "seniority"]
    assert decision.inputs["apprenticeship_months"] == "12"


def test_a_run_without_the_fact_records_none_for_each_unknown() -> None:
    """Nothing stated: every input reads none, and the months of the run too."""
    result = regular_period(
        employment=Employment(
            ccnl_id=_COMMERCIO,
            level_code="4",
            contract_type=Permanent(),
            seniority=None,
            employment_period=EmploymentPeriod(date(2019, 1, 1)),
        ),
        month=6,
    )

    (decision,) = [d for d in result.decisions if d.capability == "seniority"]
    assert decision.reason_code == REQUIRED_FACT_MISSING
    assert dict(decision.inputs) == {
        "months": "none",
        "as_of": "none",
        "source": "none",
        "months_at_run": "none",
        "apprenticeship_months": "none",
        "increments_apply": "true",
        "gated_allowances": "none",
    }


_FISM = "scuole-materne-fism"


def _fism(
    category: WorkerCategory, earned: EarnedIncrements | None = None
) -> PeriodResult:
    fact = (
        None
        if earned is None
        else SeniorityFact(
            100, date(2026, 6, 1), SenioritySource.EMPLOYER_RECORDS, earned
        )
    )
    return regular_period(
        employment=Employment(
            ccnl_id=_FISM,
            level_code="IV",
            category=category,
            contract_type=Permanent(),
            seniority=fact,
            employment_period=EmploymentPeriod(date(2010, 1, 1)),
        ),
        month=6,
    )


def test_a_worker_of_the_frozen_cohort_is_asked_the_increments_kept() -> None:
    """In service on 31 December 2015, impiegato, nothing stated: asked, provisional."""
    result = _fism(WorkerCategory.IMPIEGATO)

    (decision,) = [d for d in result.decisions if d.capability == "seniority"]
    assert decision.reason_code == REQUIRED_FACT_MISSING
    (issue,) = [i for i in result.issues if i.code == "frozen_increments_unknown"]
    assert issue.message.endswith("(SeniorityFact.earned)")


def test_a_category_outside_the_frozen_cohort_is_not_asked() -> None:
    """A dirigente is not in the cohort: no question, not applicable."""
    result = _fism(WorkerCategory.DIRIGENTE)

    (decision,) = [d for d in result.decisions if d.capability == "seniority"]
    assert decision.reason_code == NOT_APPLICABLE_BY_CONTRACT
    assert not [i for i in result.issues if i.code == "frozen_increments_unknown"]


def test_stated_frozen_increments_need_no_question() -> None:
    """The worker states the kept increments: the decision is not applicable."""
    result = _fism(WorkerCategory.IMPIEGATO, EarnedIncrements(1, Decimal("30.00")))

    (decision,) = [d for d in result.decisions if d.capability == "seniority"]
    assert decision.reason_code == NOT_APPLICABLE_BY_CONTRACT
    assert not [i for i in result.issues if i.code == "frozen_increments_unknown"]


def _tecnologi(adjustment: int | None) -> PeriodResult:
    fact = SeniorityFact(
        100,
        date(2026, 6, 1),
        SenioritySource.EMPLOYER_RECORDS,
        step_months_adjustment=adjustment,
    )
    return regular_period(
        employment=Employment(
            ccnl_id="universita-tecnologi-aran",
            level_code="TECNOLOGO",
            contract_type=Permanent(),
            seniority=fact,
            employment_period=EmploymentPeriod(date(2010, 1, 1)),
        ),
        month=6,
    )


def test_a_step_without_its_assessment_is_assumed_positive() -> None:
    """Tecnologi: no adjustment stated, so a positive assessment is assumed."""
    result = _tecnologi(None)

    assert [i.code for i in result.issues if i.code == "step_assessment_assumed"] == [
        "step_assessment_assumed"
    ]


def test_a_stated_zero_adjustment_confirms_the_step() -> None:
    """Zero months of adjustment confirm the assessment: no assumption left."""
    result = _tecnologi(0)

    assert not [i for i in result.issues if i.code == "step_assessment_assumed"]
