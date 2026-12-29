"""A run reports the provenance of the payable rules it read.

A rule whose status is ``missing`` makes the result incomplete; the weakest
status of each executed capability is in the capability report.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.assurance.models import BlockerCode
from italian_payroll_engine.assurance.rule_source.services import (
    MISSING_SOURCE_CODE,
    RuleSource,
    missing_source_issues,
    weakest_by_capability,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.family.inputs import (
    DependentRelationship,
    FamilyComposition,
)
from italian_payroll_engine.inputs import InailCoverage, NoPensionFund, WorkerCategory
from italian_payroll_engine.period.repositories import (
    BundledKnowledgeRepository,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.family.builders import (
    declared_dependent,
)
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.integration.italian_payroll_engine.surtax.residence.builders import (
    COMUNE_BELFIORE,
    REGIONE,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL, TaxSector
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.sector.models import YearRules

_METALMECCANICO = "metalmeccanico-federmeccanica"
_AGENTI = "agenti-immobiliari-fiaip"
_MISSING = RuleProvenance(status=ProvenanceStatus.MISSING, note="no source")
_ASSUMED = RuleProvenance(status=ProvenanceStatus.ASSUMED, note="no source read")


class _AssumedSeniority(BundledKnowledgeRepository):
    """Bundled rules whose CCNL seniority rule is recorded assumed."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the bundled CCNL with an ``assumed`` seniority record.

        Returns:
            The CCNL of ``ccnl_id``.
        """
        ccnl = super().load_ccnl(ccnl_id)
        increments = ccnl.parameters.seniority_increments
        assert increments is not None
        weak = increments.model_copy(update={"provenance": _ASSUMED})
        parameters = ccnl.parameters.model_copy(update={"seniority_increments": weak})
        return ccnl.model_copy(update={"parameters": parameters})


class _MissingTfrSource(BundledKnowledgeRepository):
    """Bundled rules whose TFR divisor has no source."""

    def load_year_rules(
        self, year: int, sector: TaxSector, num_employees: int
    ) -> YearRules:
        """Return the bundled rules with a ``missing`` TFR record.

        Returns:
            The rules of ``year``.
        """
        rules = super().load_year_rules(year, sector, num_employees)
        tfr = rules.tfr.model_copy(update={"provenance": _MISSING})
        return rules.model_copy(update={"tfr": tfr})


def _run(
    repo: BundledKnowledgeRepository | None = None, **kwargs: object
) -> PeriodResult:
    fields: dict[str, object] = {
        "ccnl_id": _METALMECCANICO,
        "level_code": "C3",
        "category": WorkerCategory.IMPIEGATO,
        "current_year": employment_only(),
        "employer": EmployerProfile(
            inail_rate=InailCoverage.NOT_APPLICABLE, headcount=Headcount(50)
        ),
    } | kwargs
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        seniority=new_hire(),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        opening_state=PeriodState.zero(),
        employment_period=EmploymentPeriod(date(2026, 3, 1)),
        **fields,  # type: ignore[arg-type]
    )
    return calculate_period(
        request, repo=repo or bundled_repository(), resolver=bundled_policies()
    )


class TestBundledRun:
    """Bundled data holds no ``missing`` rule, so no source issue is raised."""

    def test_report_holds_the_weakest_status_per_capability(self) -> None:
        """Executed capabilities report the status of the rules they read."""
        result = _run()
        sources = result.capability_report.rule_sources
        # The industria tax rules, the INPS and TFR rules of industria and
        # the metalmeccanico salary table and seniority were re-checked
        # against their signed texts: verified.
        assert sources["irpef"] is ProvenanceStatus.VERIFIED
        assert sources["tfr"] is ProvenanceStatus.VERIFIED
        assert sources["inps_employer"] is ProvenanceStatus.VERIFIED
        assert sources["base_salary"] is ProvenanceStatus.VERIFIED
        # The somma esente sits in its own ruleset, quoted from the law.
        assert sources["somma_esente"] is ProvenanceStatus.VERIFIED
        # A known seniority decides the increments, so their rule is read.
        assert sources["seniority"] is ProvenanceStatus.VERIFIED
        assert all(i.code != MISSING_SOURCE_CODE for i in result.issues)

    def test_assumed_rules_block_payability_without_an_issue(self) -> None:
        """An assumed rule is a blocker, not an issue: the calculation is final.

        The worker resides in Alghero, whose surtax rows are not assumed,
        and waived the renewal regime on the minimo in writing; the employer
        states it pays the EBNAIP funds.
        """
        result = _run(
            _AssumedSeniority(),
            ccnl_id=_AGENTI,
            level_code="IV",
            employer=EmployerProfile(
                inail_rate=InailCoverage.NOT_APPLICABLE,
                patron_saint_day="06-24",
                headcount=Headcount(50),
                contractual_funds=frozenset({"ebnaip_qsc", "ebnaip_quota_forfetaria"}),
            ),
            category=None,
            regione=REGIONE,
            comune_belfiore=COMUNE_BELFIORE,
            prior_year=RENEWAL_WAIVED,
        )
        weak = {
            (b.feature, b.detail)
            for b in result.blockers
            if b.code is BlockerCode.RULE_SOURCE_WEAK
        }
        assert result.assurance.calculation is CalculationStatus.FINAL
        assert ("seniority", "assumed") in weak
        assert all(detail != "derived" for _, detail in weak)
        assert not result.is_payable

    def test_surtax_and_family_rules_are_reported_when_computed(self) -> None:
        """Tables loaded for the run report their record.

        The regional table is checked on the MEF pages (``verified``); Modena
        (F257) is read in the list closed on 20 December, so its row is final
        (``derived``).
        """
        family = FamilyComposition(
            dependents=(declared_dependent(relationship=DependentRelationship.SPOUSE),)
        )
        result = _run(
            regione="IT-45",
            comune_belfiore="F257",
            family_composition=family,
            current_year=employment_only(),
        )
        sources = result.capability_report.rule_sources
        assert sources["addizionale_regionale"] is ProvenanceStatus.VERIFIED
        assert sources["addizionale_comunale"] is ProvenanceStatus.DERIVED
        assert sources["family_deductions"] is ProvenanceStatus.VERIFIED
        ids = [ruleset.id for ruleset in result.rulesets]
        assert ids == sorted(ids)
        assert len(ids) == len(set(ids))
        assert {"tax/2026/family-deductions", "surtax/2026/regionale"} <= set(ids)


class TestMissingSource:
    """A ``missing`` rule makes the result incomplete and names the rule."""

    def test_missing_tfr_source_makes_the_result_incomplete(self) -> None:
        """The TFR accrual rests on a value no source backs."""
        result = _run(_MissingTfrSource())
        (issue,) = [i for i in result.issues if i.code == MISSING_SOURCE_CODE]
        assert result.assurance.calculation is CalculationStatus.INCOMPLETE
        assert issue.status is CalculationStatus.INCOMPLETE
        assert "tfr: rule tax/2026/industria:tfr has no source" in issue.message
        assert result.capability_report.rule_sources["tfr"] is ProvenanceStatus.MISSING


class TestAggregation:
    """Statuses combine per capability; only ``missing`` raises an issue."""

    _SOURCES = (
        RuleSource("irpef", "a", ProvenanceStatus.DERIVED),
        RuleSource("irpef", "b", ProvenanceStatus.ASSUMED),
        RuleSource("irpef", "c", ProvenanceStatus.VERIFIED),
        RuleSource("tfr", "d", ProvenanceStatus.MISSING),
    )

    def test_weakest_status_per_capability(self) -> None:
        """The weakest status of each capability wins."""
        assert weakest_by_capability(self._SOURCES) == {
            "irpef": ProvenanceStatus.ASSUMED,
            "tfr": ProvenanceStatus.MISSING,
        }

    def test_one_issue_per_missing_rule(self) -> None:
        """Only the missing rule becomes an issue."""
        (issue,) = missing_source_issues(self._SOURCES)
        assert issue.code == MISSING_SOURCE_CODE
        assert "rule d" in issue.message
