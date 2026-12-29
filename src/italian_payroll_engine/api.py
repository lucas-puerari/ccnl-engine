"""PayrollEngine: unified entry point for period and year payroll computation."""

from __future__ import annotations

from decimal import localcontext
from typing import TYPE_CHECKING, Literal

from italian_payroll_engine.amount.policies import ENGINE_CONTEXT
from italian_payroll_engine.balance.opening.services import opening_state
from italian_payroll_engine.catalog import services as _catalog
from italian_payroll_engine.default.facade import FactFacade
from italian_payroll_engine.period.input.services import (
    competence_plan,
    next_tax_year,
    opening_balances,
    parse_mode,
    period_request,
    tax_year_plan,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.services import calculate_period as _calculate_period
from italian_payroll_engine.year.competence import services as _competence
from italian_payroll_engine.year.payment.facade import PlanFacade
from italian_payroll_engine.year.tax_year.services import (
    calculate_tax_year as _calculate_tax_year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.assurance.policies import EngineMode
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.balance.opening.provider.services import OpeningBalances
    from italian_payroll_engine.catalog.level.models import LevelSummary
    from italian_payroll_engine.catalog.loaders import ContractSummary
    from italian_payroll_engine.pay_item.policies import PolicyResolver
    from italian_payroll_engine.period.inputs import PeriodInput
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.provenance.ruleset.assurance.models import (
        RulesetAssurance,
    )
    from italian_payroll_engine.run.types import PeriodId
    from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
    from italian_payroll_engine.year.results import (
        CompetenceYearResult,
        TaxYearResult,
    )
    from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan

__all__ = ["PayrollEngine"]

#: Mode names accepted in place of an :class:`EngineMode` member.
type Mode = Literal["simulation", "operational"]


class PayrollEngine(FactFacade, PlanFacade):
    """Unified entry point for Italian CCNL payroll computation.

    Pass explicit ``repository`` and ``policies`` arguments to inject custom
    knowledge and policy data, useful for testing or air-gapped deployments.
    Call :meth:`bundled` to create an engine backed by the package-bundled
    data.

    The ``mode`` sets the payability policy of every result (see
    :class:`~italian_payroll_engine.assurance.policies.EngineMode`):
    ``"simulation"`` (the default) reports ruleset readiness, while
    ``"operational"`` also blocks payment from any
    ``draft`` ruleset.  Both modes compute the same amounts.

    Example::

        from datetime import date
        from italian_payroll_engine import (
            Employment, EmployerProfile, Headcount, PayrollEngine,
            PayrollRun, PeriodInput,
        )
        from italian_payroll_engine.inputs import Permanent

        engine = PayrollEngine.bundled()
        result = engine.calculate_period(PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 28),
            employment=Employment(
                ccnl_id="metalmeccanico-federmeccanica",
                level_code="C3",
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
        ))
        print(result.is_payable, result.period_net)
        for ruleset in result.rulesets:
            print(ruleset.id, ruleset.readiness)
    """

    def __init__(
        self,
        *,
        repository: KnowledgeRepository | None = None,
        policies: PolicyResolver | None = None,
        mode: EngineMode | Mode = "simulation",
    ) -> None:
        """Initialise the engine with explicit or bundled knowledge sources.

        Args:
            repository: Knowledge repository to use for CCNL, tax rules, and
                surtax tables.  Defaults to the package-bundled data.
            policies: Pre-loaded policy resolver for pay-item treatment rules.
                Defaults to the bundled Italian ruleset.  Pass an instance to
                avoid repeated JSON parsing across many calculations.
            mode: ``"simulation"`` or ``"operational"``; any other value
                raises
                :class:`~italian_payroll_engine.errors.InvalidInputError`.
        """
        self._repo: KnowledgeRepository = (
            repository if repository is not None else bundled_repository()
        )
        self._resolver: PolicyResolver = (
            policies if policies is not None else bundled_policies()
        )
        self._mode: EngineMode = parse_mode(mode)

    @classmethod
    def bundled(cls, *, mode: EngineMode | Mode = "simulation") -> PayrollEngine:
        """Create an engine backed by the package-bundled knowledge data.

        Args:
            mode: ``"simulation"`` (the default) returns amounts with their
                assurance; ``"operational"`` also requires every ruleset
                that tracks readiness to be verified.

        Returns:
            A :class:`PayrollEngine` instance using the shipped CCNL and
            policy JSON files.  The resolver is loaded once and cached on
            the instance.
        """
        return cls(mode=mode)

    @property
    def mode(self) -> EngineMode:
        """Payability policy of the results of this engine."""
        return self._mode

    def list_contracts(self, family: str | None = None) -> tuple[ContractSummary, ...]:
        """Return the contracts of the repository, of ``family`` when given.

        Returns:
            One summary per CCNL, sorted by ``ccnl_id``.
        """
        return _catalog.list_contracts(self._repo, family=family)

    def list_levels(
        self,
        ccnl_id: str,
        *,
        period: PeriodId | None = None,
        subsector: str | None = None,
    ) -> tuple[LevelSummary, ...]:
        """Return the levels of one CCNL, the ordinary ladder first, by rank.

        Args:
            ccnl_id: Slug or CNEL code; an unknown one raises ``UnknownCcnlError``.
            period: Only the levels a run of it accepts; ``None`` lists all.
            subsector: The classification of this employer sub-sector (as
                ``EmployerProfile.subsector`` states it); ``None`` lists the
                ordinary one.

        Returns:
            One summary per level, each code as ``Employment`` takes it.
        """
        return _catalog.list_levels(
            self._repo, ccnl_id, period=period, subsector=subsector
        )

    def inspect_ruleset(self, ccnl_id: str) -> RulesetAssurance:
        """Return the identity, hash and readiness of a CCNL.

        A run of the same CCNL reports the same assurance in
        ``result.rulesets``, so a caller can check readiness before
        calculating.

        Args:
            ccnl_id: Slug (e.g. ``"metalmeccanico-federmeccanica"``) or CNEL
                code of a CCNL of the repository.

        Returns:
            The assurance of the CCNL ruleset.

        A ``ccnl_id`` that matches no CCNL of the repository raises
        :class:`~italian_payroll_engine.errors.UnknownCcnlError`.
        """
        return _catalog.inspect_ruleset(self._repo, ccnl_id)

    def calculate_period(self, request: PeriodInput) -> PeriodResult:
        """Compute a single payroll run.

        Args:
            request: The run, its payment date, the employment, the employer,
                the facts of the run, the prior-year facts and the opening
                state.

        Returns:
            The :class:`~italian_payroll_engine.period.results.PeriodResult`:
            assurance and payability, issues, decisions, amounts, closing
            state, pay items, ledger entries and capability report.
        """
        with localcontext(ENGINE_CONTEXT):
            return _calculate_period(
                period_request(request),
                repo=self._repo,
                resolver=self._resolver,
                bundle_version=self._repo.bundle_version,
                mode=self._mode,
            )

    def calculate_competence_year(
        self, plan: CompetenceYearPlan
    ) -> CompetenceYearResult:
        """Compute every run of a competence year, in payment order.

        The common case: twelve months and the extra months of the CCNL,
        each paid on the plan's payment day or date.  The runs paid in the
        year settle its conguaglio on the last of them; a run paid in the
        next tax year (December paid after 12 January) opens it.  See
        :func:`~italian_payroll_engine.year.competence.services.calculate_competence_year`.

        Args:
            plan: The year, the employment, the employer, the prior-year
                facts, the facts per run, an optional calendar override, the
                payment day and dates, and the opening state.

        Returns:
            One result per run and the annual totals;
            ``next_opening_state`` opens the next competence year.

        A calendar override that drops or lowers an extra month the CCNL
        grants, or does not match its reason, raises
        :class:`~italian_payroll_engine.errors.InvalidInputError`.
        """
        with localcontext(ENGINE_CONTEXT):
            return _competence.calculate_competence_year(
                competence_plan(plan),
                repo=self._repo,
                resolver=self._resolver,
                bundle_version=self._repo.bundle_version,
                mode=self._mode,
            )

    def calculate_tax_year(self, plan: TaxYearPlan) -> TaxYearResult:
        """Compute every payment cashed in a tax year, in payment order.

        The payments of the competence years of ``plan`` attributed to its
        tax year, late payments of an earlier competence year included; the
        conguaglio falls on the last one.  See
        :func:`~italian_payroll_engine.year.tax_year.services.calculate_tax_year`.

        Args:
            plan: The tax year, its competence years and its opening state.

        Returns:
            One result per payment computed, the payments of the year and
            the conguaglio; ``next_opening_state`` opens the next tax year.
        """
        with localcontext(ENGINE_CONTEXT):
            return _calculate_tax_year(
                tax_year_plan(plan),
                repo=self._repo,
                resolver=self._resolver,
                bundle_version=self._repo.bundle_version,
                mode=self._mode,
            )

    @staticmethod
    def close_tax_year(closing_state: PeriodState) -> PeriodState:
        """Open the next tax year from the closing state of the last run.

        See :func:`~italian_payroll_engine.year.tax_year.closing.rules.close_tax_year`.

        Args:
            closing_state: ``closing_state`` of the last run of the year.

        Returns:
            The opening state of the next tax year: a fresh tax year state
            and the obligations still running.
        """
        with localcontext(ENGINE_CONTEXT):
            return next_tax_year(closing_state)

    @staticmethod
    def import_opening_balances(balances: OpeningBalances) -> PeriodState:
        """Return the state that opens a run after another provider's totals.

        The one way to start from totals the engine did not compute: a
        mid-year takeover, the INPS base of the worker's other employers of
        the year, the competence runs of an earlier tax year a late
        December follows, or recoveries still running.  The totals are
        verified against the payments that produced them.

        Args:
            balances: The totals, payments and obligations to import.

        Returns:
            The opening state, bound to ``balances.tax_year``.
        """
        with localcontext(ENGINE_CONTEXT):
            return opening_state(opening_balances(balances))
