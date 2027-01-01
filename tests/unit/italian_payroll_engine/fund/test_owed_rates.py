"""Coverage and missing rates of a fund charged on top of INPS."""

from decimal import Decimal

import pytest

from italian_payroll_engine.fund.solidarity.models import SolidarityFund, SolidarityTier
from italian_payroll_engine.fund.solidarity.services import owed_rates
from italian_payroll_engine.inputs import (
    Apprentice,
    FixedTerm,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_PROVENANCE = RuleProvenance(status=ProvenanceStatus.ASSUMED)


@pytest.mark.parametrize(
    ("fund", "contract", "category", "expected"),
    [
        (None, Permanent(), WorkerCategory.OPERAIO, None),
        (
            SolidarityFund(
                code="tiered",
                provenance=_PROVENANCE,
                wage_integration_tiers=(
                    SolidarityTier(
                        employer_rate=Decimal("0.003"),
                        employee_rate=Decimal("0.0015"),
                    ),
                ),
            ),
            Permanent(),
            WorkerCategory.OPERAIO,
            None,
        ),
        (
            SolidarityFund(
                code="covered-term",
                provenance=_PROVENANCE,
                employee_rate=Decimal("0.0015"),
                employer_rate=Decimal("0.003"),
                covers_fixed_term=True,
            ),
            FixedTerm(),
            WorkerCategory.OPERAIO,
            (Decimal("0.0015"), Decimal("0.003")),
        ),
        (
            SolidarityFund(
                code="uncovered-term",
                provenance=_PROVENANCE,
                employee_rate=Decimal("0.0015"),
                employer_rate=Decimal("0.003"),
            ),
            FixedTerm(),
            WorkerCategory.OPERAIO,
            None,
        ),
        (
            SolidarityFund(
                code="covered-executive",
                provenance=_PROVENANCE,
                employee_rate=Decimal("0.0015"),
                employer_rate=Decimal("0.003"),
            ),
            Permanent(),
            WorkerCategory.DIRIGENTE,
            (Decimal("0.0015"), Decimal("0.003")),
        ),
        (
            SolidarityFund(
                code="uncovered-executive",
                provenance=_PROVENANCE,
                employee_rate=Decimal("0.0015"),
                employer_rate=Decimal("0.003"),
                covers_executives=False,
            ),
            Permanent(),
            WorkerCategory.DIRIGENTE,
            None,
        ),
        (
            SolidarityFund(
                code="apprentice",
                provenance=_PROVENANCE,
                employee_rate=Decimal("0.0025"),
                employer_rate=Decimal("0.0075"),
            ),
            Apprentice(months_elapsed=0),
            WorkerCategory.OPERAIO,
            (Decimal("0.0025"), Decimal("0.0075")),
        ),
        (
            SolidarityFund(
                code="permanent",
                provenance=_PROVENANCE,
                employee_rate=Decimal("0.0015"),
                employer_rate=Decimal("0.003"),
            ),
            Permanent(),
            WorkerCategory.OPERAIO,
            (Decimal("0.0015"), Decimal("0.003")),
        ),
    ],
)
def test_owed_rates_respect_coverage(
    fund: SolidarityFund | None,
    contract: FixedTerm | Permanent | Apprentice,
    category: WorkerCategory,
    expected: tuple[Decimal, Decimal] | None,
) -> None:
    """Only a covered worker owes both the employee and employer shares."""
    assert owed_rates(fund, contract, category) == expected
