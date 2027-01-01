"""Role minimum component scaling and source attribution."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.rate.role.rules import (
    _reference_allowance,
    _role_level,
    with_role_minimum,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

_DAY = date(2026, 3, 1)
_ID = "edilizia-artigianato-cna"


def test_shared_allowance_monthly_uses_both_divisors() -> None:
    """The reference monthly EDR is scaled by 90% and 208/173."""
    ccnl = load_ccnl(_ID)
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    assert spec.role_minimum is not None
    allowance = next(
        a for a in ccnl.level_by_code("1").fixed_allowances if a.code == "EDR"
    )
    expected = Decimal("10.33") * (Decimal("0.90") * 208 / 173)
    result = _reference_allowance(allowance, spec.role_minimum, Decimal("0.90"))
    assert result.monthly.value_at(_DAY) == expected


def test_shared_allowance_gets_role_provenance() -> None:
    """The calculated component cites the role rule rather than the table."""
    ccnl = load_ccnl(_ID)
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    assert spec.role_minimum is not None
    allowance = next(
        a for a in ccnl.level_by_code("1").fixed_allowances if a.code == "EDR"
    )
    assert allowance.provenance != spec.role_minimum.provenance
    result = _reference_allowance(allowance, spec.role_minimum, Decimal("0.90"))
    assert result.provenance == spec.role_minimum.provenance


def test_role_level_preserves_unselected_allowances_without_duplicates() -> None:
    """Only selected components are replaced by the reference level's components."""
    ccnl = load_ccnl(_ID)
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    assert spec.role_minimum is not None
    level = ccnl.level_by_code("2")
    result = _role_level(
        level, ccnl.level_by_code("1"), spec.role_minimum, Decimal("0.90")
    )
    codes = [a.code for a in result.fixed_allowances]
    assert codes.count("EDR") == 1
    assert codes.count("CONTINGENZA") == 1
    assert "DIRETTIVO" in codes


def _role_contract() -> tuple[CCNL, CCNL]:
    """Price a caretaker at level 2.

    Returns:
        The original and priced contracts.
    """
    ccnl = load_ccnl(_ID)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        ccnl_id=_ID,
        level_code="2",
        period_id=PeriodId(year=2026, month=3),
        payment_date=_DAY,
        opening_state=PeriodState.zero(),
        roles=frozenset({"custode"}),
    )
    return ccnl, with_role_minimum(ccnl, request, WorkerCategory.OPERAIO)


def test_role_divisor_has_role_divisor_provenance() -> None:
    """The new divisor periods cite the separate divisor rule."""
    ccnl, result = _role_contract()
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    assert spec.role_minimum is not None
    assert (
        ccnl.parameters.hourly_divisor.periods[0].provenance
        != spec.role_minimum.divisor_provenance
    )
    assert (
        result.parameters.hourly_divisor.periods[0].provenance
        == spec.role_minimum.divisor_provenance
    )


def test_role_hourly_schedule_has_role_provenance() -> None:
    """The role-specific hours cite the role rule."""
    ccnl, result = _role_contract()
    spec = ccnl.parameters.hourly_pay
    priced = result.parameters.hourly_pay
    assert spec is not None
    assert spec.role_minimum is not None
    assert priced is not None
    assert spec.provenance != spec.role_minimum.provenance
    assert priced.provenance == spec.role_minimum.provenance
