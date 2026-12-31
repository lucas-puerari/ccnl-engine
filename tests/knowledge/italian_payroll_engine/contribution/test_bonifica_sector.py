"""Hand-computed FPLD month for both worker categories.

On a EUR 2,000 contribution base, an operaio
at headcount 5 owes EUR 187.13 worker (9.35667%) and EUR 586.27 employer
(29.31333%); at 20, EUR 195.13 worker (9.75667%) and EUR 602.27
employer (30.11333%). An impiegato owes the same worker amount but
EUR 541.87 and EUR 557.87 employer (27.09333% and 27.89333%).
At 15 the intermediate operaio rates are 9.45667% and 29.51333%.
CUAF 0.68% is due absent an employer exemption fact; CPDEL is not covered.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.contribution.rate.rules import resolve_rates
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.parametrize("year", [2026, 2027])
@pytest.mark.parametrize(
    ("headcount", "employee", "operaio", "impiegato", "apprentice_employer"),
    [
        (5, "0.0935667", "0.2931333", "0.2709333", "0.1194333"),
        (15, "0.0945667", "0.2951333", "0.2729333", "0.1214333"),
        (20, "0.0975667", "0.3011333", "0.2789333", "0.1274333"),
    ],
)
def test_fpld_tiers(
    year: int,
    headcount: int,
    employee: str,
    operaio: str,
    impiegato: str,
    apprentice_employer: str,
) -> None:
    """The FIS threshold is five; CIGS begins above fifteen, not at fifteen."""
    rules = load_year_rules(year, TaxSector.ENTI_PUBBLICI_ECONOMICI, headcount)
    for category, expected in (
        (WorkerCategory.OPERAIO, operaio),
        (WorkerCategory.IMPIEGATO, impiegato),
    ):
        rates = resolve_rates(rules, Permanent(), category)
        assert rates.employer_rate == Decimal(expected)
        assert rates.employee_rate == Decimal(employee)
        assert rates.employer_ivs_rate == Decimal("0.2381")
        assert rates.employee_ivs_rate == Decimal("0.0919")
    apprentice = resolve_rates(rules, Apprentice(months_elapsed=30), None)
    assert apprentice.employer_rate == Decimal(apprentice_employer)
    assert apprentice.employee_rate == Decimal(employee) - Decimal("0.0919") + Decimal(
        "0.0584"
    )


@pytest.mark.parametrize(
    ("headcount", "level", "employer_rate", "employee_rate"),
    [
        (5, "D100", "0.2931333", "0.0935667"),
        (20, "D100", "0.3011333", "0.0975667"),
        (5, "A134", "0.2709333", "0.0935667"),
        (20, "A134", "0.2789333", "0.0975667"),
    ],
)
def test_bundle_uses_fpld_without_agricultural_zone(
    headcount: int, level: str, employer_rate: str, employee_rate: str
) -> None:
    """Both categories at both sizes use UniEmens, not agricultural facts."""
    assert (
        load_ccnl("consorzi-di-bonifica-snebi").meta.tax_sector
        is TaxSector.ENTI_PUBBLICI_ECONOMICI
    )
    result = regular_period(
        ccnl_id="consorzi-di-bonifica-snebi",
        level_code=level,
        employer=EmployerProfile(headcount=Headcount(headcount)),
    )
    assert not any("agricultural_zone" in blocker.detail for blocker in result.blockers)
    components = result.contribution_breakdown.components
    assert any(
        c.name == "ivs_employer" and c.rate == Decimal("0.2381") for c in components
    )
    assert any(
        c.name == "non_ivs_employer"
        and c.rate == Decimal(employer_rate) - Decimal("0.2381")
        for c in components
    )
    base = next(c.base for c in components if c.name == "ivs_employer")
    # ENPAIA, impiegati alone: 41.12 worker and 65.78 employer on 2,055.79.
    fund = [c for c in components if c.name.startswith("occupational_")]
    worker = sum(c.amount for c in fund if c.name.endswith("_employee"))
    enpaia = sum(c.amount for c in fund) - worker
    enrolled = level == "A134"
    assert (worker, enpaia) == (
        (Decimal("41.12"), Decimal("65.78")) if enrolled else (0, 0)
    )
    assert result.contribution_breakdown.employer == enpaia + money(
        base * Decimal("0.2381")
    ) + money(base * (Decimal(employer_rate) - Decimal("0.2381")))
    assert result.contribution_breakdown.employee == worker + money(
        base * Decimal(employee_rate)
    )


@pytest.mark.parametrize(
    ("category", "covered"),
    [("operaio", True), ("impiegato", False), ("quadro", False)],
)
def test_sickness_only_covers_operai(category: str, covered: bool) -> None:
    """The circular charges sickness only for operai of the consortium."""
    assert (
        load_sick_pay_rates().covers(
            "enti-pubblici-economici",
            category,
            "permanent",
            "consorzi-di-bonifica-snebi",
        )
        is covered
    )
