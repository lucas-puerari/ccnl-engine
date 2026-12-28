"""Unit tests for calculation status, issues and decisions on results."""

from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from ccnl_engine import PeriodFacts
from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    DecisionOrigin,
    IssueCause,
)
from ccnl_engine.inputs import FamilyComposition
from ccnl_engine.period.services import bundled_policies, bundled_repository
from ccnl_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from ccnl_engine.year.competence.services import (
    calculate_competence_year,
)
from tests.integration.ccnl_engine.surtax.residence.builders import resident
from tests.knowledge.ccnl_engine.balance.builders import (
    fresh_tax_year,
)
from tests.knowledge.ccnl_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.unit.ccnl_engine.builders import EMPLOYER_50, year_plan

if TYPE_CHECKING:
    from ccnl_engine.year.results import CompetenceYearResult

_FINAL = CalculationStatus.FINAL
_PROVISIONAL = CalculationStatus.PROVISIONAL
_INCOMPLETE = CalculationStatus.INCOMPLETE
_REJECTED = CalculationStatus.REJECTED

_SOURCE = SourceLocation(
    source_document=SourceDocument(
        document_id="dlgs-360-1998",
        title="D.Lgs. 360/1998",
        kind=SourceKind.LEGGE,
    ),
    section="Art. 1",
)


def _issue(
    status: CalculationStatus, code: str = "surtax_table_unknown"
) -> CalculationIssue:
    return CalculationIssue(
        code=code, message="table not found", status=status, cause=IssueCause.RULE
    )


def _decision(**overrides: Any) -> CalculationDecision:  # noqa: ANN401
    base = CalculationDecision(
        capability="regional_surtax",
        status=_FINAL,
        reason_code="table_found",
        rule="regional_surtax_brackets",
        rule_version="2026",
        inputs={"regione": "ER", "taxable": Decimal("25000.00")},
        amount=Decimal("412.50"),
    )
    return replace(base, **overrides)


@pytest.fixture(scope="module")
def year_result() -> CompetenceYearResult:
    """Compute the standard year (13 runs) through the real pipeline.

    Returns:
        The year result of a metalmeccanico C3 worker in 2026, resident in
        Alghero.
    """
    return calculate_competence_year(
        year_plan(
            2026,
            "metalmeccanico-federmeccanica",
            "C3",
            employer=replace(EMPLOYER_50, contractual_funds=frozenset()),
            facts=resident(PeriodFacts(family_composition=FamilyComposition())),
            opening_state=fresh_tax_year(2026, leave_balances=()),
            current_year=employment_only(2026),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


class TestCalculationStatus:
    """Severity order and aggregation of statuses."""

    def test_severity_follows_declaration_order(self) -> None:
        """Final is the least severe status, rejected the most severe."""
        ranks = [s.severity for s in CalculationStatus]
        assert ranks == [0, 1, 2, 3]
        assert list(CalculationStatus) == [
            _FINAL,
            _PROVISIONAL,
            _INCOMPLETE,
            _REJECTED,
        ]

    def test_values_are_stable_strings(self) -> None:
        """Values are the lower-case names callers serialize."""
        assert [s.value for s in CalculationStatus] == [
            "final",
            "provisional",
            "incomplete",
            "rejected",
        ]

    def test_worst_of_nothing_is_final(self) -> None:
        """An empty collection of statuses is final."""
        assert CalculationStatus.worst([]) is _FINAL

    @pytest.mark.parametrize(
        ("statuses", "expected"),
        [
            ((_FINAL,), _FINAL),
            ((_REJECTED, _PROVISIONAL), _REJECTED),
            ((_PROVISIONAL, _INCOMPLETE), _INCOMPLETE),
            ((_FINAL, _PROVISIONAL, _FINAL), _PROVISIONAL),
        ],
    )
    def test_worst_uses_severity_not_alphabetical_order(
        self,
        statuses: tuple[CalculationStatus, ...],
        expected: CalculationStatus,
    ) -> None:
        """Worst picks by severity; alphabetically 'provisional' > 'incomplete'."""
        assert CalculationStatus.worst(iter(statuses)) is expected


class TestCalculationIssue:
    """Validation and immutability of issues."""

    def test_stores_fields(self) -> None:
        """Code, message, status and source are kept as given."""
        issue = CalculationIssue(
            code="surtax_table_unknown",
            message="no table for region ZZ",
            status=_INCOMPLETE,
            source=_SOURCE,
            cause=IssueCause.RULE,
        )
        assert issue.code == "surtax_table_unknown"
        assert issue.status is _INCOMPLETE
        assert issue.source == _SOURCE

    def test_source_defaults_to_none(self) -> None:
        """An issue without a normative source is allowed."""
        assert _issue(_PROVISIONAL).source is None

    @pytest.mark.parametrize("code", ["", "Unknown", "unknown-table", "1st", "a b"])
    def test_rejects_non_snake_case_code(self, code: str) -> None:
        """Codes must be lower snake case to stay machine-readable."""
        with pytest.raises(ValueError, match="lower snake case"):
            _issue(_INCOMPLETE, code=code)

    def test_fact_names_the_missing_input(self) -> None:
        """A fact is optional and, when given, a public input field."""
        assert _issue(_PROVISIONAL).fact is None
        issue = CalculationIssue("x", "unknown", _PROVISIONAL, fact="employment_income")
        assert issue.fact == "employment_income"
        with pytest.raises(ValueError, match="fact must be one of"):
            CalculationIssue("x", "unknown", _PROVISIONAL, fact="prior_income")

    def test_the_cause_is_the_fact_or_stated(self) -> None:
        """A fact makes the cause ``fact``; without one a cause is required."""
        named = CalculationIssue(
            "x", "m", _PROVISIONAL, fact="employment_income", cause=IssueCause.RULE
        )
        assert named.cause is IssueCause.FACT
        for cause in (None, IssueCause.FACT):
            with pytest.raises(ValueError, match="names no fact"):
                CalculationIssue("x", "m", _PROVISIONAL, cause=cause)

    def test_rejects_empty_message(self) -> None:
        """An issue must explain itself."""
        with pytest.raises(ValueError, match="message must not be empty"):
            CalculationIssue(code="x", message="", status=_INCOMPLETE)

    def test_is_frozen(self) -> None:
        """Issues cannot be mutated after construction."""
        issue = _issue(_INCOMPLETE)
        with pytest.raises(FrozenInstanceError):
            issue.code = "other"  # type: ignore[misc]


class TestCalculationDecision:
    """Validation and immutability of decisions."""

    def test_stores_fields(self) -> None:
        """All fields are kept, inputs as a read-only mapping."""
        decision = _decision(source=_SOURCE)
        assert decision.capability == "regional_surtax"
        assert decision.reason_code == "table_found"
        assert decision.inputs == {"regione": "ER", "taxable": Decimal("25000.00")}
        assert decision.rule_version == "2026"
        assert decision.amount == Decimal("412.50")
        assert decision.source == _SOURCE

    def test_defaults(self) -> None:
        """Inputs default to empty; source and amount to None."""
        decision = CalculationDecision(
            capability="regional_surtax",
            status=_INCOMPLETE,
            reason_code="table_unknown",
            rule="regional_surtax_brackets",
            rule_version="2026",
        )
        assert decision.inputs == {}
        assert decision.source is None
        assert decision.amount is None
        assert decision.origin is DecisionOrigin.ENGINE

    def test_caller_supplied_decision_cites_no_source(self) -> None:
        """A value the caller gave in place of a rule has no bundled source."""
        caller = DecisionOrigin.CALLER_SUPPLIED
        assert _decision(origin=caller).origin is caller
        with pytest.raises(ValueError, match="cannot cite a source"):
            _decision(origin=caller, source=_SOURCE)

    def test_inputs_are_frozen(self) -> None:
        """The inputs mapping cannot be mutated in place."""
        decision = _decision()
        with pytest.raises(TypeError):
            decision.inputs["regione"] = "ZZ"  # type: ignore[index]

    def test_inputs_are_copied(self) -> None:
        """Mutating the caller's mapping does not change the decision."""
        inputs: dict[str, Decimal | str] = {"regione": "ER"}
        decision = _decision(inputs=inputs)
        inputs["regione"] = "ZZ"
        assert decision.inputs == {"regione": "ER"}

    def test_rejects_non_snake_case_reason_code(self) -> None:
        """Reason codes must be lower snake case."""
        with pytest.raises(ValueError, match="reason_code"):
            _decision(reason_code="Table Found")

    @pytest.mark.parametrize("field", ["capability", "rule", "rule_version"])
    def test_rejects_empty_identifiers(self, field: str) -> None:
        """Capability, rule and rule version are required and non-empty."""
        with pytest.raises(ValueError, match=f"{field} must not be empty"):
            _decision(**{field: ""})

    @pytest.mark.parametrize("amount", ["NaN", "Infinity"])
    def test_rejects_non_finite_amount(self, amount: str) -> None:
        """Amounts must be finite."""
        with pytest.raises(ValueError, match="amount must be finite"):
            _decision(amount=Decimal(amount))

    def test_is_frozen(self) -> None:
        """Decisions cannot be mutated after construction."""
        decision = _decision()
        with pytest.raises(FrozenInstanceError):
            decision.amount = Decimal(0)  # type: ignore[misc]


class TestPeriodResultStatus:
    """Status of a period result is derived from its issues."""

    def test_computed_result_is_final_without_issues(
        self, year_result: CompetenceYearResult
    ) -> None:
        """No capability raises issues yet: every result is final."""
        period = year_result.period_results[0]
        assert period.issues == ()
        assert period.assurance.calculation is _FINAL

    def test_status_is_worst_issue_status(
        self, year_result: CompetenceYearResult
    ) -> None:
        """The period status is the most severe status among its issues."""
        period = replace(
            year_result.period_results[0],
            issues=(_issue(_PROVISIONAL), _issue(_INCOMPLETE), _issue(_PROVISIONAL)),
        )
        assert period.assurance.calculation is _INCOMPLETE


class TestYearResultStatus:
    """Status and issues of a year result aggregate its periods."""

    def test_computed_year_is_final_without_issues(
        self, year_result: CompetenceYearResult
    ) -> None:
        """A year of issue-free periods is final."""
        assert year_result.issues == ()
        assert year_result.assurance.calculation is _FINAL

    def test_empty_year_assessed_nothing_and_is_not_payable(
        self, year_result: CompetenceYearResult
    ) -> None:
        """A year without periods has no issues and is never payable."""
        empty = replace(year_result, period_results=())
        assert empty.issues == ()
        assert empty.assurance.evidence == "missing"
        assert not empty.is_payable

    def test_status_is_worst_period_status(
        self, year_result: CompetenceYearResult
    ) -> None:
        """The year status is the worst period status; issues keep run order."""
        first_run, *middle_runs, last_run = year_result.period_results
        first = _issue(_PROVISIONAL, code="first")
        second = _issue(_REJECTED, code="second")
        third = _issue(_INCOMPLETE, code="third")
        year = replace(
            year_result,
            period_results=(
                replace(first_run, issues=(first,)),
                *middle_runs,
                replace(last_run, issues=(second, third)),
            ),
        )
        assert year.assurance.calculation is _REJECTED
        assert year.issues == (first, second, third)


def test_year_issues_are_listed_once(year_result: CompetenceYearResult) -> None:
    """An issue repeated on every run is listed once, at its first run.

    The same code with another message is a different issue and is kept.
    """
    first_run, second_run, *rest = year_result.period_results
    repeated = _issue(_PROVISIONAL, code="repeated")
    other = CalculationIssue(
        code="repeated",
        message="another message",
        status=_PROVISIONAL,
        cause=IssueCause.RULE,
    )
    year = replace(
        year_result,
        period_results=(
            replace(first_run, issues=(repeated,)),
            replace(second_run, issues=(repeated, other)),
            *(replace(r, issues=(repeated,)) for r in rest),
        ),
    )
    assert year.issues == (repeated, other)
