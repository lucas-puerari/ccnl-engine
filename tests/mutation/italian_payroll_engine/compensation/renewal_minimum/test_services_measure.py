"""What the measure of the increment reads: the sub-sector and the tables.

Chimica E3, June 2026: 1,911.29, and 1,837.29 before the renewal of 2025.  The
fibre sector has tables of its own: 1,853.29, and 1,784.29 before.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.renewal_minimum.services import (
    regular_increment,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, calculate_period
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_JUNE = date(2026, 6, 1)
_CHIMICA = "chimica-farmaceutica-federchimica"
_FIAVET = "agenzie-viaggio-fiavet"
_RINNOVO = load_variable_pay_rules(2026).rinnovo


def _regular(ccnl_id: str, level: str, subsector: str | None) -> Decimal:
    """Return the increment of a whole month at the full minimo, June 2026.

    Returns:
        The amount :func:`regular_increment` measures.
    """
    ccnl = load_ccnl(ccnl_id)
    paid = next(item for item in ccnl.levels if item.code == level)
    own = paid.base_salary_by_subsector.get(subsector or "", paid.base_salary)
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=ccnl,
            level=paid.model_copy(update={"base_salary": own}),
            tctx=SimpleNamespace(competence=_JUNE),
        ),
        request=SimpleNamespace(employer=SimpleNamespace(subsector=subsector)),
        var_pay_rules=SimpleNamespace(rinnovo=_RINNOVO),
        proration=SimpleNamespace(hourly=None),
        regular_chain=MonthlyPayChain(
            base=own.value_at(_JUNE), seniority=Decimal(0), allowances=()
        ),
    )
    return regular_increment(cast("RunContext", ctx))


def _inputs(
    ccnl_id: str, level: str, subsector: str | None = None
) -> dict[str, object]:
    """Return what the decision of the June 2026 run states.

    Returns:
        The inputs of the renewal decision.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50), subsector=subsector),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 27),
            ccnl_id=ccnl_id,
            level_code=level,
            seniority=new_hire(2026),
            sector=EmploymentSector.PRIVATE,
            opening_state=PeriodState.zero(),
            weekly_hours=WeeklyHours(Decimal(40)),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(25_000)),
        ),
        repo=BundledKnowledgeRepository(),
        resolver=bundled_policies(),
    )
    (decision,) = (
        d for d in result.decisions if d.capability == "rinnovo_substitute_tax"
    )
    return dict(decision.inputs)


@pytest.mark.parametrize(
    ("subsector", "before", "increment"),
    [(None, "1837.29", "74.00"), ("fibre", "1784.29", "69.00")],
)
def test_the_increment_starts_from_the_table_of_the_subsector(
    subsector: str | None, before: str, increment: str
) -> None:
    """1,911.29 less 1,837.29 = 74.00; fibre 1,853.29 less 1,784.29 = 69.00."""
    assert _regular(_CHIMICA, "E3", subsector) == Decimal(increment)
    stated = _inputs(_CHIMICA, "E3", subsector)
    assert stated["pre_renewal_minimum"] == Decimal(before)
    assert stated["increment"] == Decimal(increment)


def test_tables_without_a_listed_renewal_hold_no_measured_increment() -> None:
    """Fiavet lists no renewal: its first table of the window, and no increment."""
    assert _regular(_FIAVET, "4", None) == Decimal(0)
    stated = _inputs(_FIAVET, "4")
    assert stated["minimum"] == Decimal("1640.69")
    assert stated["table_from"] == "2024-06-01"
    assert "increment" not in stated
