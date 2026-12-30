"""Standard INPS rate selection (permanent and fixed-term contracts)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.apprenticeship.rules import (
    apprentice_employer_ivs_rate,
    apprentice_employer_rate,
    first_level_employer_rate,
)
from italian_payroll_engine.contribution.cigs.models import with_cigs_indotto
from italian_payroll_engine.contribution.cuaf.models import with_cuaf_exemption
from italian_payroll_engine.contribution.fis.models import with_fis_reduction
from italian_payroll_engine.contribution.naspi.rules import naspi_surcharge
from italian_payroll_engine.contribution.zone.models import with_zone_reduction
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.contribution.rate.models import InpsRates
    from italian_payroll_engine.employer.inputs import EmployerProfile
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.inputs import Contract as Employment
    from italian_payroll_engine.sector.models import YearRules


@dataclass(frozen=True)
class ContributionRates:
    """Employee and employer INPS rates resolved for one scenario."""

    employee_rate: Decimal
    employee_ivs_rate: Decimal
    employer_rate: Decimal
    employer_ivs_rate: Decimal


def inps_employer_rate(
    rates: InpsRates, category: WorkerCategory | None, *, fixed_term: bool = False
) -> Decimal:
    """Return the employer rate applicable to a worker category.

    Returns:
        The fixed-term rate of the category for a fixed-term worker when the
        sector gives one, else the rate of the category, else the general
        employer rate.
    """
    if category is None:
        return rates.employer_rate
    if fixed_term and category in rates.employer_fixed_term_rate_by_category:
        return rates.employer_fixed_term_rate_by_category[category]
    return rates.employer_rate_by_category.get(category, rates.employer_rate)


CATEGORY_RATE_ASSUMED_CODE = "employer_rate_category_assumed"


def category_rate_issue(
    rules: YearRules, employment: Employment, category: WorkerCategory | None
) -> CalculationIssue | None:
    """Return the issue of an employer rate chosen without a worker category.

    When a sector sets employer rates by category (e.g. artigianato:
    impiegati and quadri 24.71%) and the worker has no category, the
    general tier rate applies, which is the rate of the operai.  The result
    is provisional until the category is declared.

    Returns:
        A provisional issue, or ``None`` when the rate did not depend on a
        missing category (apprentices use their statutory rates).
    """
    inps = rules.inps
    if (
        inps is None
        or category is not None
        or not inps.employer_rate_by_category
        or isinstance(employment, Apprentice)
    ):
        return None
    categories = ", ".join(sorted(c.value for c in inps.employer_rate_by_category))
    return CalculationIssue(
        code=CATEGORY_RATE_ASSUMED_CODE,
        capability="inps_employer",
        message=(
            "inps_employer: the level fixes no worker category and none was "
            f"declared, so the general employer rate {inps.employer_rate} "
            f"applies instead of the rate for {categories}; declare the "
            "category of the employment"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="category",
    )


def resolve_rates(
    rules: YearRules, employment: Employment, category: WorkerCategory | None
) -> ContributionRates:
    """Resolve INPS rates for an employment type and worker category.

    Apprentices use the statutory reduced rates (L. 296/2006 art. 1 c. 773,
    headcount already resolved in ``rules.apprentice``), without the NASpI
    surcharge (L. 92/2012 art. 2 c. 29 lett. c); a first-level apprentice
    the 5% of D.Lgs. 150/2015 art. 32 c. 1 (``first_level_employer_rate``).
    Other contracts add the
    surcharge of
    :func:`~italian_payroll_engine.contribution.naspi.rules.naspi_surcharge` to the
    employer rate only; the IVS rate is unchanged
    because the surcharge is a non-IVS component (NASpI fund).

    Returns:
        ContributionRates with employee and employer rates for the scenario.

    Raises:
        TypeError: If ``rules.inps`` or ``rules.apprentice`` is None (domestic
            model sectors must take the flat-hour path in compute() instead).
    """
    if rules.inps is None or rules.apprentice is None:
        msg = (
            "resolve_rates requires standard INPS rates; "
            "domestic sectors must use the flat-hour path in compute()"
        )
        raise TypeError(msg)
    if (
        isinstance(employment, Apprentice)
        and employment.programme is ApprenticeshipProgramme.FIRST_LEVEL
    ):
        first = first_level_employer_rate(rules.apprentice, employment.months_elapsed)
        return ContributionRates(
            employee_rate=rules.apprentice.employee_rate,
            employee_ivs_rate=rules.apprentice.employee_ivs_rate,
            employer_rate=first,
            employer_ivs_rate=first,
        )
    if isinstance(employment, Apprentice):
        emp_rate = rules.apprentice.employee_rate
        er_rate = apprentice_employer_rate(rules.apprentice, employment.months_elapsed)
        return ContributionRates(
            employee_rate=emp_rate,
            employee_ivs_rate=rules.apprentice.employee_ivs_rate,
            employer_rate=er_rate,
            employer_ivs_rate=apprentice_employer_ivs_rate(
                rules.apprentice, employment.months_elapsed
            ),
        )
    surcharge = naspi_surcharge(rules, employment, category)
    public = rules.inps.public_naspi
    fixed = isinstance(employment, FixedTerm)
    ordinary_naspi = public.employer_rate if fixed and public is not None else 0
    return ContributionRates(
        employee_rate=rules.inps.employee_rate,
        employee_ivs_rate=rules.inps.employee_ivs_rate,
        employer_rate=(
            inps_employer_rate(rules.inps, category, fixed_term=fixed)
            + surcharge.rate
            + ordinary_naspi
        ),
        employer_ivs_rate=rules.inps.employer_ivs_rate,
    )


def with_employer_facts(rules: YearRules, employer: EmployerProfile) -> YearRules:
    """Return ``rules`` with the cuts and charges the employer's facts select.

    INPS circ. 5/2025 par. 2.1 includes apprentices in ordinary FIS, which
    eligible employers pay at 0.30% rather than 0.50%. On EUR 1,570 the
    reduced shares are 3.14 and 1.57 instead of 5.23 and 2.62; IVS is unchanged.
    CUAF, agricultural zone and CIGS of an indotto use the ordinary rates.

    Returns:
        The adjusted rules, flagged where a fact is unknown, or ``rules``
        itself for the domestic model without standard INPS rates.
    """
    inps = rules.inps
    if inps is None:
        return rules
    headcount = employer.headcount.value
    rates = with_fis_reduction(inps, employer.fis_reduction, headcount)
    apprentice = rules.apprentice
    if rates is not inps and employer.fis_reduction is True and apprentice is not None:
        cut = present(inps.fis_reduction)
        apprentice = apprentice.model_copy(
            update={
                "employee_rate": apprentice.employee_rate - cut.employee_rate,
                "employer_rate_months_0_11": apprentice.employer_rate_months_0_11
                - cut.employer_rate,
                "employer_rate_months_12_23": apprentice.employer_rate_months_12_23
                - cut.employer_rate,
                "employer_rate_after": apprentice.employer_rate_after
                - cut.employer_rate,
            }
        )
    rates = with_cuaf_exemption(rates, employer.cuaf_exemption)
    rates = with_zone_reduction(rates, employer.agricultural_zone)
    rates = with_cigs_indotto(rates, employer.cigs_indotto, headcount)
    return rules.model_copy(update={"inps": rates, "apprentice": apprentice})
