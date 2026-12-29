"""Requests of the configuration scenarios, with every public fact stated.

The configuration tests assert outcomes, pay items and blockers of targeted
combinations (a change of level or category, a contribution threshold, an
absence across months, a termination, two provinces, the surtax saldo and
acconto, the 12 January cash limit).  Each scenario states every fact a
caller could leave to its default, so that a blocker the test expects comes
from the configuration under test, not from a fact left unknown.

Workers, hired on 1 January 2026, full time on a 40-hour week, enrolled
after 1995, TFR kept in the company, no pension fund, resident in Alghero
(Sardegna) with no dependant, 2025 income of 40,000 EUR and no other
employment in 2026:

- Commercio (Confcommercio) 4th level, impiegato, of an employer of 50 that
  pays EBT and Fondo Est;
- Federmeccanica C3, operaio or impiegato, of an industrial employer of 50.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    ContributionHistory,
    CurrentYearTaxFacts,
    EmployerActivity,
    EmploymentChange,
    EmploymentPeriod,
    EmploymentSector,
    FamilyComposition,
    InailCoverage,
    NoPensionFund,
    PeriodState,
    Permanent,
    PriorYearTaxFacts,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

__all__ = [
    "COMMERCIO",
    "FEDERMECCANICA",
    "HIRED",
    "RESIDENT_ALGHERO",
    "commercio_l4",
    "employer",
    "federmeccanica_c3",
    "period",
    "year",
]

COMMERCIO = "commercio-confcommercio"
FEDERMECCANICA = "metalmeccanico-federmeccanica"
HIRED = date(2026, 1, 1)
_FULL_TIME = WeeklyHours(Decimal(40))
#: Resident in Alghero (Sardegna), no dependant.
RESIDENT_ALGHERO = PeriodFacts(
    regione="IT-88",
    comune_belfiore="A192",
    family_composition=FamilyComposition(),
)
_PRIOR = PriorYearTaxFacts(employment_income=Decimal(40_000))
_CURRENT = CurrentYearTaxFacts.employment_only(2026, HIRED)


def _employment(
    ccnl_id: str,
    level_code: str,
    category: WorkerCategory,
    period: EmploymentPeriod,
) -> Employment:
    return Employment(
        ccnl_id=ccnl_id,
        level_code=level_code,
        category=category,
        seniority=new_hire(),
        employment_period=period,
        weekly_hours=_FULL_TIME,
        full_time_weekly_hours=_FULL_TIME,
        contribution_history=ContributionHistory(date(2005, 3, 1)),
        sector=EmploymentSector.PRIVATE,
        roles=frozenset(),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )


def commercio_l4(period: EmploymentPeriod | None = None) -> Employment:
    """Return the Commercio 4th-level impiegato hired on 1 January 2026.

    Returns:
        The employment, open-ended unless ``period`` is given.
    """
    return _employment(
        COMMERCIO, "4", WorkerCategory.IMPIEGATO, period or EmploymentPeriod(HIRED)
    )


def federmeccanica_c3(category: WorkerCategory) -> Employment:
    """Return the Federmeccanica C3 of ``category`` hired on 1 January 2026.

    Returns:
        The open-ended employment.
    """
    return _employment(FEDERMECCANICA, "C3", category, EmploymentPeriod(HIRED))


def employer(ccnl_id: str) -> EmployerProfile:
    """Return the employer of 50 of ``ccnl_id``.

    Commercio: it pays EBT and Fondo Est, so no elemento distinto replaces
    them.

    Returns:
        The employer profile.
    """
    funds = frozenset({"ebt", "fondo_est"}) if ccnl_id == COMMERCIO else None
    return EmployerProfile(
        headcount=Headcount(50),
        activity=EmployerActivity.OTHER,
        provincial_pay_element=False,
        contractual_funds=funds,
        # The oracles leave the INAIL premium out of the employer cost.
        inail_rate=InailCoverage.NOT_APPLICABLE,
    )


def period(
    employment: Employment,
    month: int,
    *,
    facts: PeriodFacts = RESIDENT_ALGHERO,
    payment_date: date | None = None,
) -> PeriodInput:
    """Return the regular run of ``month`` 2026, the first of the employment.

    Only January has no history to carry: a later month opened with the
    zero state has an ``opening_state_unknown`` blocker.

    Returns:
        The request, paid on the 28th unless ``payment_date`` is given.
    """
    return PeriodInput(
        run=PayrollRun.regular(2026, month),
        payment_date=payment_date or date(2026, month, 28),
        employment=employment,
        employer=employer(employment.ccnl_id),
        facts=facts,
        prior_year=_PRIOR,
        current_year=_CURRENT,
    )


def year(
    employment: Employment,
    *,
    facts: PeriodFacts = RESIDENT_ALGHERO,
    periods: dict[int, PeriodFacts] | None = None,
    changes: tuple[EmploymentChange, ...] = (),
    payment_dates: dict[str, date] | None = None,
    opening_state: PeriodState | None = None,
) -> CompetenceYearPlan:
    """Return the 2026 competence year of ``employment``.

    Returns:
        The plan; ``periods`` replaces the facts of the months it lists.
    """
    return CompetenceYearPlan(
        year=2026,
        employment=employment,
        employer=employer(employment.ccnl_id),
        default_facts=facts,
        periods=periods or {},
        prior_year=_PRIOR,
        current_year=_CURRENT,
        employment_changes=changes,
        payment_dates=payment_dates or {},
        opening_state=opening_state,
    )
