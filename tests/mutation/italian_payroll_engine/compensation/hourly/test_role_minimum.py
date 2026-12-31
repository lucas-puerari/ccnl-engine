"""Selective replacement of a role's hourly components."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.rate.role.rules import with_role_minimum
from italian_payroll_engine.inputs import LodgingHeating, ServiceLodging, WorkerCategory

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_DAY = date(2026, 3, 1)
_AGREEMENT = "edilizia-artigianato-cna"
_OPER = WorkerCategory.OPERAIO


def _request(
    roles: frozenset[str], lodging: ServiceLodging | None = None
) -> PeriodCalculationRequest:
    """Supply only the input facts the rule reads.

    Returns:
        The request stub with a working level, roles and lodging.
    """
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            level_code="2",
            held_roles=roles,
            service_lodging=lodging,
        ),
    )


@pytest.mark.parametrize(
    ("agreement", "category", "roles"),
    [
        ("edilizia-ance", _OPER, frozenset({"custode"})),
        (_AGREEMENT, WorkerCategory.IMPIEGATO, frozenset({"custode"})),
        (_AGREEMENT, _OPER, frozenset()),
    ],
)
def test_other_workers_keep_the_original_contract(
    agreement: str, category: WorkerCategory, roles: frozenset[str]
) -> None:
    """Only a matching worker in a contract with the rule gets separate pay."""
    ccnl = load_ccnl(agreement)
    assert with_role_minimum(ccnl, _request(roles), category) is ccnl


@pytest.mark.parametrize(
    ("lodging", "share"),
    [
        (None, Decimal(".90")),
        (ServiceLodging(LodgingHeating.CENTRAL), Decimal(".80")),
        (ServiceLodging(LodgingHeating.CENTRAL, non_resident_rooms=1), Decimal(".90")),
    ],
)
def test_role_prices_the_reference_components(
    lodging: ServiceLodging | None, share: Decimal
) -> None:
    """Pay national and territorial components apart, keeping the other level."""
    ccnl = load_ccnl(_AGREEMENT)
    reference = ccnl.level_by_code("1")
    edr = next(a for a in reference.fixed_allowances if a.code == "EDR")
    territorial = edr.model_copy(update={"code": "its", "hourly": edr.monthly})
    reference = reference.model_copy(
        update={
            "fixed_allowances": (*reference.fixed_allowances, territorial),
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "levels": tuple(
                reference if level.code == "1" else level for level in ccnl.levels
            )
        }
    )
    result = with_role_minimum(ccnl, _request(frozenset({"custode"}), lodging), _OPER)
    level = result.level_by_code("2")
    assert result.level_by_code("1") is reference
    assert result.parameters.hourly_divisor.value_at(_DAY) == 208
    assert level.base_salary.value_at(_DAY).quantize(Decimal(".01")) == (
        Decimal("1097.30") * share * 208 / 173
    ).quantize(Decimal(".01"))
    allowances = {a.code: a for a in level.fixed_allowances}
    assert allowances["CONTINGENZA"].monthly.value_at(_DAY) == Decimal("512.58")
    hourly = allowances["its"].hourly
    assert hourly is not None
    assert hourly.value_at(_DAY) == Decimal("10.33") * share
    spec = result.parameters.hourly_pay
    assert spec is not None
    assert spec.weekly_hours_by_level["2"] == 48
    assert spec.holiday_hours_of("2") == 10
