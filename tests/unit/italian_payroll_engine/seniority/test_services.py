"""The seniority of a run: required, missing, and the reason it records."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.seniority.inputs import (
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.seniority.models import SeniorityIncrements
from italian_payroll_engine.seniority.services import (
    FACT,
    INCREMENTS_APPLIED,
    NOT_APPLICABLE_BY_CONTRACT,
    REASONS,
    REQUIRED_FACT_MISSING,
    ZERO_CONFIRMED,
    RunSeniority,
    run_seniority,
    seniority_decision,
    seniority_months_at,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)
from tests.knowledge.italian_payroll_engine.support import POSTAL_FISE

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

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
    assert issue.message.startswith(
        "the level pays seniority increments or allowances gated by months of service "
        "(gated: PREMIO_5, PREMIO_10)"
    )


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
    assert issue.message.startswith(
        "the CCNL credits past apprenticeship towards seniority increments: "
        "the increments shown count the service only"
    )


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
    assert issue.message.startswith(
        "the salary step assumes a positive assessment; state zero months of "
        "adjustment to confirm it"
    )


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


_AUTOFERRO = "autoferrotranvieri-internavigatori"
_JUNE_RUN = PayrollRun.regular(2026, 6)


class _SingleAgreementRepository(BundledKnowledgeRepository):
    """Use a test agreement with otherwise bundled policy tables."""

    def __init__(self, agreement: CCNL) -> None:
        self.agreement = agreement

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the test agreement for its own identifier.

        Returns:
            The test agreement, or the bundled agreement for any other id.
        """
        if ccnl_id == self.agreement.meta.ccnl_id:
            return self.agreement
        return super().load_ccnl(ccnl_id)


def _context(
    employment: Employment,
    run: PayrollRun = _JUNE_RUN,
    *,
    agreement: CCNL | None = None,
) -> RunContext:
    request = replace(period(employment, run.month), run=run).calculation_request()
    repo = (
        bundled_repository()
        if agreement is None
        else _SingleAgreementRepository(agreement)
    )
    return build_context(request, repo, bundled_policies())


def test_fixed_term_farm_worker_does_not_need_seniority() -> None:
    """Operai agricoli art. 54 reserves the Area 2 increments to permanent staff."""
    end = date(2026, 12, 31)
    ctx = _context(
        Employment(
            ccnl_id="operai-agricoli-florovivaisti",
            level_code="Area2",
            contract_type=FixedTerm(term_ends_on=end),
            employment_period=EmploymentPeriod(date(2026, 1, 1), end),
        ),
    )

    assert run_seniority(ctx).required is False


def test_december_quattordicesima_does_not_count_service_before_hire() -> None:
    """Autoferrotranvieri art. 19: a July hire takes the late payment in December.

    June wages price the payment, but the personal service reference is no
    earlier than July 1. Service recognised from that hire date is zero months.
    """
    hired = date(2026, 7, 1)
    ctx = _context(
        Employment(
            ccnl_id=_AUTOFERRO,
            level_code="140",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        ),
        PayrollRun.fourteenth(2026, 12),
    )

    assert run_seniority(ctx).months == 0


@pytest.mark.parametrize(("hire_day", "months"), [(15, 24), (16, 23)])
def test_run_counts_the_anav_anniversary_only_with_more_than_fifteen_days_left(
    hire_day: int, months: int
) -> None:
    """ANAV art. 47: March 15 leaves 16 days; March 16 leaves exactly 15."""
    hired = date(2024, 3, hire_day)
    ctx = _context(
        Employment(
            ccnl_id="noleggio-autobus-conducente-anav",
            level_code="A1",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact(
                0, hired, SenioritySource.EMPLOYER_RECORDS, apprenticeship_months=0
            ),
        ),
        PayrollRun.regular(2026, 3),
    )

    assert run_seniority(ctx).months == months


@pytest.fixture
def category_agreement() -> CCNL:
    """Build a test agreement with level 2 increments for clerks and a trainee rate.

    Returns:
        The postal level with a clerk-only ordinary table, a EUR 10 apprentice
        increment and half credit for past training on eligible ordinary increments.
    """
    ccnl = load_ccnl(POSTAL_FISE)
    rules = ccnl.parameters.seniority_increments
    increments = SeniorityIncrements(
        cadence_months=24,
        maximum_count=1,
        amount_by_level={},
        amount_by_level_by_category={
            WorkerCategory.IMPIEGATO: rules.amount_by_level_by_category[
                WorkerCategory.IMPIEGATO
            ]
        },
        apprentice_amount=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2024, 1, 1), valid_until=None, value=Decimal(10)
                ),
            )
        ),
        apprenticeship_credit_share=Decimal("0.5"),
    )
    return ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"seniority_increments": increments}
            )
        }
    )


def _postal_worker(category: WorkerCategory | None) -> Employment:
    return Employment(
        ccnl_id=POSTAL_FISE,
        level_code="2",
        category=category,
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(date(2024, 6, 1)),
        seniority=SeniorityFact(24, date(2026, 6, 1), SenioritySource.PAYSLIP),
    )


def test_ordinary_increments_do_not_apply_outside_the_listed_category(
    category_agreement: CCNL,
) -> None:
    """An operaio does not qualify for the clerk-only increments."""
    ctx = _context(_postal_worker(WorkerCategory.OPERAIO), agreement=category_agreement)

    assert run_seniority(ctx).increments is False


def test_apprentice_increment_applies_even_without_an_ordinary_category_amount(
    category_agreement: CCNL,
) -> None:
    """An operaio apprentice uses the training rate rather than the clerk table."""
    worker = replace(
        _postal_worker(WorkerCategory.OPERAIO),
        contract_type=Apprentice(months_elapsed=24),
    )
    ctx = _context(worker, agreement=category_agreement)

    assert run_seniority(ctx).increments is True


@pytest.mark.parametrize(
    ("category", "apprenticeship_months", "missing"),
    [
        pytest.param(WorkerCategory.OPERAIO, None, False, id="no-eligible-increment"),
        pytest.param(WorkerCategory.IMPIEGATO, None, True, id="credit-unconfirmed"),
        pytest.param(WorkerCategory.IMPIEGATO, 0, False, id="no-training-confirmed"),
    ],
)
def test_past_training_duration_is_needed_only_for_unconfirmed_credit(
    category_agreement: CCNL,
    category: WorkerCategory,
    apprenticeship_months: int | None,
    missing: bool,
) -> None:
    """Only a worker eligible for half credit needs to state past training."""
    worker = replace(
        _postal_worker(category),
        seniority=SeniorityFact(
            24,
            date(2026, 6, 1),
            SenioritySource.PAYSLIP,
            apprenticeship_months=apprenticeship_months,
        ),
    )
    ctx = _context(worker, agreement=category_agreement)

    assert run_seniority(ctx).apprenticeship_missing is missing


def test_missing_category_issue_keeps_the_seniority_capability_and_citation() -> None:
    """FISE art. 35: at 24 months operai earn an increment and clerks do not."""
    ctx = _context(_postal_worker(None))

    issue = run_seniority(ctx).issue()

    assert issue is not None
    assert issue.code == "seniority_category_unknown"
    assert issue.capability == "seniority"
    provenance = load_ccnl(POSTAL_FISE).parameters.seniority_increments.provenance
    assert provenance is not None
    assert issue.source == provenance.location


@pytest.fixture
def uncited_agreement() -> CCNL:
    """Build a custom agreement with optional metadata omitted.

    Returns:
        The agreement without a ruleset identity or seniority citation.
    """
    ccnl = load_ccnl(_COMMERCIO)
    rules = ccnl.parameters.seniority_increments.model_copy(update={"provenance": None})
    return ccnl.model_copy(
        update={
            "ruleset": None,
            "parameters": ccnl.parameters.model_copy(
                update={"seniority_increments": rules}
            ),
        }
    )


@pytest.mark.parametrize("cited", [True, False], ids=["cited", "uncited"])
def test_decision_carries_the_agreement_seniority_citation(
    uncited_agreement: CCNL, cited: bool
) -> None:
    """Carry the Art. 205 location from the rule; omit it for an uncited rule."""
    agreement = load_ccnl(_COMMERCIO) if cited else uncited_agreement
    published = load_ccnl(_COMMERCIO).parameters.seniority_increments.provenance
    assert published is not None
    expected = published.location if cited else None
    ctx = _context(commercio_l4(), agreement=agreement)
    run = run_seniority(ctx)

    assert run.source == expected
    assert seniority_decision(ctx, run).source == expected


@pytest.mark.parametrize("versioned", [True, False], ids=["ruleset", "year"])
def test_decision_uses_the_ruleset_version_or_falls_back_to_the_competence_year(
    uncited_agreement: CCNL, versioned: bool
) -> None:
    """Prefer the agreement's version to the run year when both are available."""
    agreement = load_ccnl(_COMMERCIO) if versioned else uncited_agreement
    ruleset = load_ccnl(_COMMERCIO).ruleset
    assert ruleset is not None
    expected = ruleset.version if versioned else "2026"
    ctx = _context(commercio_l4(), agreement=agreement)

    assert seniority_decision(ctx, run_seniority(ctx)).rule_version == expected


@pytest.mark.parametrize(
    ("fact", "status", "amount"),
    [
        pytest.param(
            SeniorityFact(37, date(2026, 6, 1), SenioritySource.PAYSLIP),
            CalculationStatus.FINAL,
            Decimal("20.66"),
            id="one-triennial-increment",
        ),
        pytest.param(None, CalculationStatus.PROVISIONAL, None, id="unknown-service"),
    ],
)
def test_decision_publishes_only_a_determined_amount(
    fact: SeniorityFact | None, status: CalculationStatus, amount: Decimal | None
) -> None:
    """Commercio art. 205: 37 months pays one level-4 increment of EUR 20.66."""
    worker = replace(commercio_l4(EmploymentPeriod(date(2023, 5, 1))), seniority=fact)
    ctx = _context(worker)

    decision = seniority_decision(ctx, run_seniority(ctx))

    assert (decision.status, decision.amount) == (status, amount)


@pytest.mark.parametrize(
    ("run", "expected"),
    [
        pytest.param(
            replace(
                _run(
                    fact=SeniorityFact(
                        30,
                        date(2026, 5, 1),
                        SenioritySource.PAYSLIP,
                        apprenticeship_months=0,
                    ),
                    gated=("PREMIO_5", "PREMIO_10"),
                ),
                months=31,
            ),
            {
                "months": "30",
                "as_of": "2026-05-01",
                "source": "payslip",
                "months_at_run": "31",
                "apprenticeship_months": "0",
                "increments_apply": "true",
                "gated_allowances": "PREMIO_5,PREMIO_10",
            },
            id="reported-and-aged-service",
        ),
        pytest.param(
            _run(),
            {
                "months": "30",
                "as_of": "2026-06-01",
                "source": "payslip",
                "months_at_run": "30",
                "apprenticeship_months": "none",
                "increments_apply": "true",
                "gated_allowances": "none",
            },
            id="unknown-training",
        ),
        pytest.param(
            _run(fact=None, increments=False),
            {
                "months": "none",
                "as_of": "none",
                "source": "none",
                "months_at_run": "none",
                "apprenticeship_months": "none",
                "increments_apply": "false",
                "gated_allowances": "none",
            },
            id="unknown-service",
        ),
    ],
)
def test_decision_serializes_seniority_inputs(
    run: RunSeniority, expected: dict[str, str]
) -> None:
    """Keep the reported and aged service distinct, including zero and unknown."""
    ctx = _context(commercio_l4())

    assert seniority_decision(ctx, run).inputs == expected


@pytest.mark.parametrize(
    ("hired", "adjustment", "missing"),
    [
        pytest.param(date(2019, 6, 1), None, True, id="paid-unconfirmed-step"),
        pytest.param(date(2019, 6, 1), 0, False, id="confirmed-step"),
        pytest.param(date(2020, 6, 1), None, False, id="step-not-yet-payable"),
    ],
)
def test_assessment_is_needed_only_for_a_paid_unconfirmed_step(
    hired: date, adjustment: int | None, missing: bool
) -> None:
    """Tecnologi art. 6: the six-year step is paid from the following January."""
    ctx = _context(
        Employment(
            ccnl_id="universita-tecnologi-aran",
            level_code="TECNOLOGO",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact(
                0,
                hired,
                SenioritySource.EMPLOYER_RECORDS,
                step_months_adjustment=adjustment,
            ),
        )
    )

    assert run_seniority(ctx).assessment_missing is missing


@pytest.mark.parametrize(
    ("hired", "missing"),
    [(date(2015, 12, 31), True), (date(2016, 1, 1), False)],
    ids=["in-service-when-frozen", "hired-after-freeze"],
)
def test_run_identifies_the_worker_with_unstated_frozen_increments(
    hired: date, missing: bool
) -> None:
    """FISM art. 44: ask staff in service at the freeze what they kept."""
    ctx = _context(
        Employment(
            ccnl_id="scuole-materne-fism",
            level_code="IV",
            category=WorkerCategory.IMPIEGATO,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
        )
    )

    run = run_seniority(ctx)

    assert run.category is WorkerCategory.IMPIEGATO
    assert run.frozen_missing is missing


@pytest.mark.parametrize(
    ("roles", "gated"),
    [
        pytest.param(frozenset(), (), id="without-role"),
        pytest.param(
            frozenset({"specific_legacy_midwife"}),
            ("SPECIFIC_LEGACY_MIDWIFE",),
            id="legacy-midwife",
        ),
    ],
)
def test_run_lists_only_gated_allowances_for_held_roles(
    roles: frozenset[str], gated: tuple[str, ...]
) -> None:
    """AIOP-ARIS D1: the eight-year allowance is gated for legacy midwives only."""
    ctx = _context(
        Employment(
            ccnl_id="sanita-privata-aiop-aris",
            level_code="D1",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2000, 1, 1)),
            roles=roles,
        )
    )

    assert run_seniority(ctx).gated == gated
