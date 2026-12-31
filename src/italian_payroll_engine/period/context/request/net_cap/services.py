"""The net cap of an apprentice's pay on the lower contributions.

During the training the pay stays within the net pay of a qualified worker of
the level.  Pulizia artigianato art. 58 point 7 says the same of the worker
kept on: "la stessa regola si applica al lavoratore ex apprendista che continui
a godere del più favorevole regime contributivo per il periodo successivo alla
qualificazione" (``CCNLParameters.net_cap_after_training``).
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.apprenticeship.completion.rules import (
    contribution_contract,
    training_end,
)
from italian_payroll_engine.apprenticeship.net_cap.rules import capped_on_contributions
from italian_payroll_engine.compensation.element.types import ApprenticeshipScaling
from italian_payroll_engine.contribution.rate.rules import resolve_rates
from italian_payroll_engine.employment.contract.types import Permanent
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.period.context.request.chain.services import base_chain

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.context.agreement.services import RunContract
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["net_capped", "stretch_capped"]

_WHOLE = ApprenticeshipScaling(Decimal(1), (), ())


def _on_lower_contributions(
    request: PeriodCalculationRequest,
    contract: RunContract,
    completed: Apprentice | None,
) -> Apprentice | None:
    """Return the apprentice whose contributions the run pays, if capped.

    Returns:
        The apprentice in training; the one of a completed training while the
        apprentice rates last, when the clause caps that pay too; else ``None``.
    """
    if isinstance(request.contract_type, Apprentice):
        return request.contract_type
    if completed is None or not contract.ccnl.parameters.net_cap_after_training:
        return None
    period = request.employment_period
    end = training_end(
        contract.ccnl,
        contract.level,
        completed,
        None if period is None else period.started_on,
    )
    return contribution_contract(completed, end, contract.tctx.competence)


def _capped(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    apprentice: Apprentice,
    pay: tuple[MonthlyPayChain, ApprenticeshipScaling | None],
) -> tuple[MonthlyPayChain, ApprenticeshipScaling | None]:
    """Cap ``pay`` at the net pay of a permanent worker of the level.

    Returns:
        ``pay`` itself when it stays within, else the pair of
        :func:`capped_on_contributions`.
    """
    chain, scaling = pay
    rules = contract.year_rules
    qualified, _ = base_chain(
        replace(request, contract_type=Permanent()), contract, worker_category
    )
    capped, reduced = capped_on_contributions(
        chain,
        scaling or _WHOLE,
        qualified,
        resolve_rates(rules, apprentice, worker_category).employee_rate,
        resolve_rates(rules, Permanent(), worker_category).employee_rate,
    )
    return pay if capped is chain else (capped, reduced)


def net_capped(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    completed: Apprentice | None,
    pay: tuple[MonthlyPayChain, ApprenticeshipScaling | None],
) -> tuple[MonthlyPayChain, ApprenticeshipScaling | None]:
    """Cap the pay at the qualified worker's net on contributions.

    Returns:
        ``pay``, the chain and scaling of the month, when no clause caps it or
        it stays within; else those lowered to the net pay of the level.
    """
    apprentice = _on_lower_contributions(request, contract, completed)
    in_training = apprentice is request.contract_type
    if (
        contract.ccnl.parameters.apprentice_net_cap is None
        or apprentice is None
        or (in_training and pay[1] is None)
    ):
        return pay
    return _capped(request, contract, worker_category, apprentice, pay)


def stretch_capped(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    chains: tuple[MonthlyPayChain, MonthlyPayChain],
    scaling: ApprenticeshipScaling | None,
) -> tuple[MonthlyPayChain, MonthlyPayChain]:
    """Cap the two stretches of the month an apprenticeship ends inside.

    The whole month is charged the rates of the apprentice.  A training paid at
    a lower level, without ``scaling``, is left as it is.

    Returns:
        The chain of the training and the one of the days after it, each
        capped when the clause reaches it.
    """
    before, after = chains
    apprentice = request.contract_type
    parameters = contract.ccnl.parameters
    if parameters.apprentice_net_cap is None or not isinstance(apprentice, Apprentice):
        return chains
    if scaling is not None:
        before = _capped(
            request, contract, worker_category, apprentice, (before, scaling)
        )[0]
    if parameters.net_cap_after_training:
        after = _capped(
            request, contract, worker_category, apprentice, (after, _WHOLE)
        )[0]
    return before, after
