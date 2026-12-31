"""Every payment cashed in one tax year, whatever its competence year."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.year.payment.sequence.services import (
    Engine,
    compute_payments,
)
from italian_payroll_engine.year.payment.sequence.validators import (
    validate_competence_order,
)
from italian_payroll_engine.year.payment.services import (
    check_opening,
    prepare_year,
    tax_year_payments,
    tax_year_schedule,
)
from italian_payroll_engine.year.results import TaxYearResult

if TYPE_CHECKING:
    from italian_payroll_engine.pay_item.policies import PolicyResolver
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan

__all__ = ["calculate_tax_year"]


def calculate_tax_year(
    plan: TaxYearPlan,
    *,
    repo: KnowledgeRepository,
    resolver: PolicyResolver,
    bundle_version: str | None = None,
    mode: EngineMode = EngineMode.SIMULATION,
) -> TaxYearResult:
    """Compute every payment of a tax year, in payment order.

    Payments must also close competence months in order, even across
    competence years. Equal payment dates use run order. The whole pending
    sequence is checked against the opening state before computation.

    The payments are the runs of ``plan.competence_years`` attributed to
    ``plan.tax_year`` by their payment date (TUIR art. 51 c. 1), after
    those already closed in ``plan.opening_state``.  Every payment is
    computed on the withholding schedule of all of them, so the IRPEF
    projection counts the payments actually made in the year and the
    conguaglio falls on the last one. A late prior-year payment must
    precede all later competence months, not be interleaved with them.
    A payment the opening state already closed is not computed
    again: resuming an interrupted plan on the state it reached gives the
    same closing state as one uninterrupted pass.  A run of the tax year
    whose competence date has no base salary of its level is not computed
    and is listed in ``uncovered_runs``, as in
    :func:`~italian_payroll_engine.year.competence.services.calculate_competence_year`;
    when no run
    of a competence year has a base
    salary, :class:`~italian_payroll_engine.errors.MissingRuleError` of
    its first run is raised.

    Args:
        plan: The tax year, its competence years and its opening state.
        repo: Knowledge repository the runs read; the facade passes its own.
        resolver: Policy resolver of the pay-item treatments.
        bundle_version: Knowledge-bundle version propagated to each result.
        mode: Payability policy of every payment.

    Returns:
        One result per payment computed, the payments of the tax year and
        the closing state, whose ``conguaglio`` names the last payment.

    Raises:
        InvalidInputError: When the opening state is of another tax year or
            holds totals of unidentified payments, a planned run is closed
            with another payment, no run of the plans is paid in the tax
            year, or a competence year is rejected (calendar override,
            employment, payment dates).
    """
    effective_repo = repo
    tax_year = plan.tax_year
    opening = check_opening(plan.opening_state, tax_year, "TaxYearPlan.opening_state")
    # The ratei of each competence year count the absences and the hours the
    # opening state records, as a competence year opened on it would.
    years = tuple(
        prepare_year(replace(p, opening_state=opening), effective_repo)
        for p in plan.competence_years
    )
    pending = tax_year_payments(years, tax_year, opening)
    validate_competence_order(pending, opening, "TaxYearPlan.competence_years")
    if not pending and not opening.cash.payments:
        msg = (
            f"no run of the competence years {[p.year for p in plan.competence_years]}"
            f" is paid in tax year {tax_year}"
        )
        raise InvalidInputError(msg, field="TaxYearPlan", feature="tax_year")
    results: tuple[PeriodResult, ...] = ()
    if pending:
        results = compute_payments(
            pending,
            tax_year_schedule(tax_year, opening, pending),
            opening,
            Engine(effective_repo, resolver, bundle_version, mode),
            cash_year_facts=plan.current_year,
        )
    return TaxYearResult(
        results,
        opening,
        mode=mode,
        bundle_version=bundle_version,
        tax_year=tax_year,
        payments=(*opening.cash.payments, *(p.payment for p in pending)),
        uncovered_runs=tuple(
            u for y in years for u in y.uncovered if u.payment.tax_year == tax_year
        ),
    )
