"""Shared helpers for legal scenarios: one bundled engine and request builders."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    CurrentYearTaxFacts,
    InailCoverage,
    NoPensionFund,
    PeriodState,
    Permanent,
    PriorYearTaxFacts,
)
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.balance.builders import (
    fresh_tax_year,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

ENGINE = PayrollEngine.bundled()

COMMERCIO = "commercio-confcommercio"
COOP_SOCIALI = "cooperative-sociali"
DOMESTIC = "lavoro-domestico-non-convivente"
POSTAL_FISE = "servizi-postali-appalto-fise"
PA_FUNZIONI_CENTRALI = "funzioni-centrali-aran"

#: Ledger account of the flat taxes of the substitute regimes.
_SUBSTITUTE_TAX = "substitute_tax"

#: Employer of 50 employees, the headcount the scenarios assume.
EMPLOYER = EmployerProfile(
    inail_rate=InailCoverage.NOT_APPLICABLE,
    provincial_pay_element=False,
    headcount=Headcount(50),
)
#: A Servizi postali employer without second-level bargaining (art. 34 c. 3).
POSTAL_EMPLOYER = EmployerProfile(
    inail_rate=InailCoverage.NOT_APPLICABLE,
    provincial_pay_element=False,
    headcount=Headcount(50),
    second_level_premium=False,
)


def regular_period(
    *,
    ccnl_id: str = COMMERCIO,
    level_code: str = "4",
    year: int = 2026,
    month: int = 1,
    payment_date: date | None = None,
    employment: Employment | None = None,
    employer: EmployerProfile = EMPLOYER,
    events: tuple[WorkEvent, ...] = (),
    opening_state: PeriodState | None = None,
    regione: str | None = None,
    comune_belfiore: str | None = None,
    prior_year: PriorYearTaxFacts = RENEWAL_WAIVED,
    contributable_hours: ContributableHours | None = None,
    current_year: CurrentYearTaxFacts | None = None,
    ordinary_hours_worked: ContributableHours | None = None,
    engine: PayrollEngine | None = None,
    work_province: str | None = None,
) -> PeriodResult:
    """Compute one regular payroll run through the public facade.

    ``employment``, when given, replaces ``ccnl_id`` and ``level_code``;
    otherwise the worker is a
    :func:`~tests.knowledge.italian_payroll_engine.seniority.builders.new_hire`
    with no TFR fund
    (:func:`~tests.knowledge.italian_payroll_engine.severance.builders.no_tfr_fund`)
    whose TFR
    accrues in the company, not enrolled in a pension fund.  ``prior_year`` defaults to
    :data:`~tests.integration.italian_payroll_engine.irpef.declaration.builders.RENEWAL_WAIVED`.
    ``engine`` replaces the bundled one (:data:`ENGINE`); ``work_province``
    is the province of work, unstated by default.

    Returns:
        The engine result for the requested run.
    """
    return (engine or ENGINE).calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=year, month=month),
            payment_date=payment_date or date(year, month, 27),
            employment=employment
            or Employment(
                ccnl_id=ccnl_id,
                level_code=level_code,
                seniority=new_hire(year),
                roles=frozenset(),
                tfr_fund=no_tfr_fund(year),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=employer,
            facts=PeriodFacts(
                contributable_hours=contributable_hours,
                ordinary_hours_worked=ordinary_hours_worked,
                events=events,
                regione=regione,
                comune_belfiore=comune_belfiore,
                work_province=work_province,
            ),
            prior_year=prior_year,
            opening_state=opening_state or PeriodState.zero(),
            current_year=current_year,
        )
    )


@cache
def history(
    employment: Employment,
    month: int,
    *,
    employer: EmployerProfile = EMPLOYER,
    facts: PeriodFacts = PeriodFacts(),  # noqa: B008
    prior_year: PriorYearTaxFacts = RENEWAL_WAIVED,
    year: int = 2026,
) -> PeriodState:
    """Return the state the regular runs of ``year`` before ``month`` close.

    A scenario of a month after January opens with the history of the same
    worker: the regular runs of the months before it, without events, paid
    on the 27th, from a tax year that carries nothing from the year before
    and no other employment
    (:func:`~tests.knowledge.italian_payroll_engine.balance.builders.fresh_tax_year`).

    Returns:
        The closing state of the run of the month before ``month``, or the
        state that opens ``year`` for January.
    """
    if month == 1:
        return fresh_tax_year(year)
    opening = history(
        employment,
        month - 1,
        employer=employer,
        facts=facts,
        prior_year=prior_year,
        year=year,
    )
    previous = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=year, month=month - 1),
            payment_date=date(year, month - 1, 27),
            employment=employment,
            employer=employer,
            facts=facts,
            prior_year=prior_year,
            opening_state=opening,
        )
    )
    return previous.closing_state


def substitute_tax(result: PeriodResult) -> Decimal:
    """Return the total substitute tax posted to the ledger for one run.

    Returns:
        Sum of all ledger entries on the substitute-tax account.
    """
    return sum(
        (
            entry.amount
            for entry in result.ledger_entries
            if entry.account == _SUBSTITUTE_TAX
        ),
        Decimal(0),
    )


def remitted(result: PeriodResult, code: str) -> Decimal:
    """Return the amount of one run under an F24 codice tributo.

    Returns:
        Sum of the remittance summary lines of ``result`` with ``code``.
    """
    return sum(
        (
            line.amount
            for line in result.remittance_summary()
            if line.remittance_code == code
        ),
        Decimal(0),
    )
