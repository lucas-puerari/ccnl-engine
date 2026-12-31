"""Ordinary wage integration contributions selected by employer activity.

INPS circular 76/2022, p. 7, reproduces D.Lgs. 148/2015 art. 13(1):
construction operai 4.70%, stone-working operai 3.30%, and the impiegati
and quadri of either activity 1.70% through 50 employees and 2.00% above.
The same circular applies these rates to apprentices. The sector tables
already contain the general industrial CIGO and any CIGS; only the CIGO
difference is added here, leaving every other contribution intact.  An
artisan employer of such an activity is in no fund of art. 26-27, so above
15 employees it also owes the CIGS (art. 20 c. 3-bis: "datori di lavoro non
coperti dai fondi di cui agli articoli 26, 27 e 40 e che [...] abbiano
occupato mediamente più di quindici dipendenti"), 0.90% of which 0.30% on
the worker (art. 23 c. 1-bis), absent from the artigianato tables.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.regime.models import EmployerActivity
from italian_payroll_engine.sector.models import YearRules

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

__all__ = ["cigo_activity", "with_activity_cigo"]

_CIGS_EMPLOYER = Decimal("0.006")
_CIGS_EMPLOYEE = Decimal("0.003")
_CIGS_FROM = 15

_OPERAI_CIGO = {
    EmployerActivity.CONSTRUCTION: Decimal("0.047"),
    EmployerActivity.STONE_WORKING: Decimal("0.033"),
}


def cigo_activity(
    ccnl: CCNL, stated: EmployerActivity | None
) -> EmployerActivity | None:
    """Return the activity that puts an employer of ``ccnl`` under the CIGO.

    Returns:
        ``stated``, else the one the CCNL takes for its employers
        (``meta.cigo_activity_default``); ``None`` when it is not one of
        ``meta.cigo_activities``.
    """
    meta = ccnl.meta
    activity = meta.cigo_activity_default if stated is None else stated
    return activity if activity in meta.cigo_activities else None


def with_activity_cigo(
    rules: YearRules,
    sector: TaxSector,
    activity: EmployerActivity | None,
    headcount: int,
) -> YearRules:
    """Replace the sector's CIGO with the rate for the employer's activity.

    The generic industria rate is already included in both permanent and
    apprentice rates; artigianato includes no CIGO. The industria CIGS and
    all IVS rates remain unchanged; an artisan employer above 15 employees
    adds the CIGS on the workers other than the apprentices. The apprentice
    rate is that of an operaio, as in the INPS circular's apprenticeship
    provision.

    Returns:
        Rates with only the employer's activity-dependent CIGO adjusted, and
        the artisan CIGS above 15 employees.
    """
    inps = rules.inps
    if inps is None or activity not in _OPERAI_CIGO:
        return rules
    if sector not in {TaxSector.INDUSTRIA, TaxSector.ARTIGIANATO}:
        return rules
    general = (
        (Decimal("0.017") if headcount <= 50 else Decimal("0.020"))
        if sector is TaxSector.INDUSTRIA
        else Decimal(0)
    )
    office = Decimal("0.017") if headcount <= 50 else Decimal("0.020")
    operai_delta = _OPERAI_CIGO[activity] - general
    office_delta = office - general
    cigs = sector is TaxSector.ARTIGIANATO and headcount > _CIGS_FROM
    cigs_employer = _CIGS_EMPLOYER if cigs else Decimal(0)
    cigs_employee = _CIGS_EMPLOYEE if cigs else Decimal(0)
    by_category = dict(inps.employer_rate_by_category)
    for category in (WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO):
        by_category[category] = (
            inps.employer_rate_by_category.get(category, inps.employer_rate)
            + office_delta
            + cigs_employer
        )
        # Artisan sector tiers differ between operai and office workers;
        # their base category rates must not receive the operaio increment.
    updated = inps.model_copy(
        update={
            "employer_rate": inps.employer_rate + operai_delta + cigs_employer,
            "employer_rate_by_category": by_category,
            "employee_rate": inps.employee_rate + cigs_employee,
            "wage_integration_employer_rate": (
                inps.wage_integration_employer_rate + operai_delta + cigs_employer
            ),
            "wage_integration_employee_rate": (
                inps.wage_integration_employee_rate + cigs_employee
            ),
        }
    )
    apprentice = rules.apprentice
    if apprentice is not None:
        apprentice = apprentice.model_copy(
            update={
                "employer_rate_months_0_11": (
                    apprentice.employer_rate_months_0_11 + operai_delta
                ),
                "employer_rate_months_12_23": (
                    apprentice.employer_rate_months_12_23 + operai_delta
                ),
                "employer_rate_after": apprentice.employer_rate_after + operai_delta,
            }
        )
    return rules.model_copy(update={"inps": updated, "apprentice": apprentice})
