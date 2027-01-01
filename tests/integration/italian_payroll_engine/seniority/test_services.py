"""The seniority of a run: required, missing, and the reason it records."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    Permanent,
)
from italian_payroll_engine.seniority.inputs import (
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.seniority.services import (
    NOT_APPLICABLE_BY_CONTRACT,
    REQUIRED_FACT_MISSING,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult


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
