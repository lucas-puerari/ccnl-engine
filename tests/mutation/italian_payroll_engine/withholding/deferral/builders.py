"""Years of a Metalmeccanico C3 worker around a deferred IRPEF shortfall.

Year N is 2026 with a 20,000 EUR fringe benefit in December: its IRPEF
exceeds the December and thirteenth pay, so the conguaglio leaves a
shortfall.  Year N+1 is modelled as 2026 opening with a deferral of the
conguaglio 2025, the only year whose rules the bundle holds.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.event.facade import FringeEvent
from italian_payroll_engine.irpef.declaration.inputs import (
    PriorYearTaxFacts,
    ShortfallDeferralRequest,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall
from italian_payroll_engine.year.competence.services import (
    calculate_competence_year,
)
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.event.facade import AbsenceEvent
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.year.results import CompetenceYearResult

__all__ = [
    "CCNL",
    "DEFERRAL_REQUEST",
    "YEAR",
    "decision_amount",
    "deferred_lines",
    "opening_with_deferral",
    "year_n",
    "year_n1",
    "year_n_with_request",
    "year_n_without_request",
]

CCNL = "metalmeccanico-federmeccanica"
YEAR = 2026
_FRINGE = FringeEvent(event_date=date(YEAR, 12, 5), amount=Decimal(20000))
DEFERRAL_REQUEST = ShortfallDeferralRequest(signed_on=date(YEAR, 12, 10))


def year_n(
    request: ShortfallDeferralRequest | None,
    employment_period: EmploymentPeriod | None = None,
) -> CompetenceYearResult:
    """Return year N, with or without the worker's deferral request.

    Returns:
        The competence year result.
    """
    return calculate_competence_year(
        year_plan(
            YEAR,
            CCNL,
            "C3",
            events={12: (_FRINGE,)},
            prior_year=PriorYearTaxFacts(shortfall_deferral=request),
            employment_period=employment_period,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


@cache
def year_n_without_request() -> CompetenceYearResult:
    """Return year N without a deferral request, computed once.

    Returns:
        The competence year result.
    """
    return year_n(None)


@cache
def year_n_with_request() -> CompetenceYearResult:
    """Return year N with the deferral request, computed once.

    Returns:
        The competence year result.
    """
    return year_n(DEFERRAL_REQUEST)


def decision_amount(result: PeriodResult, capability: str, reason: str) -> Decimal:
    """Return the amount of the only decision of ``capability`` for ``reason``.

    Returns:
        The decision amount.
    """
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == capability and d.reason_code == reason
    )
    assert decision.amount is not None
    return decision.amount


def opening_with_deferral(irpef: str) -> PeriodState:
    """Return the opening state of N+1 carrying ``irpef`` deferred from N.

    Returns:
        The opening state.
    """
    deferred = DeferredShortfall(
        tax_year=YEAR - 1,
        signed_on=date(YEAR - 1, 12, 10),
        deferred_from=date(YEAR - 1, 12, 1),
        irpef=Decimal(irpef),
    )
    return PeriodState(
        cash=TaxCashState(
            tax_year=YEAR,
            obligations=EmploymentObligations(deferred_shortfall=(deferred,)),
        )
    )


def year_n1(
    opening: PeriodState | None,
    events: dict[int, tuple[AbsenceEvent, ...]] | None = None,
    employment_period: EmploymentPeriod | None = None,
) -> CompetenceYearResult:
    """Return year N+1 from ``opening``.

    Returns:
        The competence year result.
    """
    return calculate_competence_year(
        year_plan(
            YEAR,
            CCNL,
            "C3",
            events=events,
            opening_state=opening,
            employment_period=employment_period,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def deferred_lines(result: PeriodResult) -> list[tuple[str, Decimal]]:
    """Return the deferred IRPEF lines (code 1066) of ``result``.

    Returns:
        The entry id and amount of each line.
    """
    return [
        (e.entry_id, e.amount)
        for e in result.ledger_entries
        if e.account == AccountKind.ORDINARY_TAX and e.remittance_code == "1066"
    ]
