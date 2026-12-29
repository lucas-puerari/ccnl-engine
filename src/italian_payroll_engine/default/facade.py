"""The facts a scenario needs, on the engine's facade."""

from __future__ import annotations

from decimal import localcontext
from typing import TYPE_CHECKING

from italian_payroll_engine.amount.policies import ENGINE_CONTEXT
from italian_payroll_engine.default.services import required_facts
from italian_payroll_engine.period.input.services import period_request
from italian_payroll_engine.period.services import calculate_period

if TYPE_CHECKING:
    from italian_payroll_engine.assurance.policies import EngineMode
    from italian_payroll_engine.default.services import RequiredFact
    from italian_payroll_engine.pay_item.policies import PolicyResolver
    from italian_payroll_engine.period.inputs import PeriodInput
    from italian_payroll_engine.period.ports import KnowledgeRepository

__all__ = ["FactFacade"]


class FactFacade:
    """The fact check of :class:`~italian_payroll_engine.PayrollEngine`."""

    _repo: KnowledgeRepository
    _resolver: PolicyResolver
    _mode: EngineMode

    def required_facts(self, request: PeriodInput) -> tuple[RequiredFact, ...]:
        """Return the facts the run of ``request`` needs and was not given.

        The run is computed, as :meth:`calculate_period` computes it; a fact
        is ``missing`` when one of its blockers names it, ``assumed`` when the
        run took the field's default for a fact it does not yet report.
        Each entry says the field, the capability, the consequence of the
        omission and, for an enumeration, its values: ask the caller for
        them rather than deducing one.

        Args:
            request: The run.

        Returns:
            The facts, in the order of the registry of input defaults.
        """
        with localcontext(ENGINE_CONTEXT):
            result = calculate_period(
                period_request(request),
                repo=self._repo,
                resolver=self._resolver,
                bundle_version=self._repo.bundle_version,
                mode=self._mode,
            )
            return required_facts(request, result)
