"""The divisor of the workers on shifts and the monthly hour of part-time staff."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.hourly.components.rules import on_shift, rateo
from italian_payroll_engine.working_time.hourly.models import HourlyVariants
from italian_payroll_engine.working_time.models import TimeSupplements
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

_RECORD = RuleProvenance(status=ProvenanceStatus.MISSING)
_PARTS = (("base_salary", Decimal(3400)),)
_BASE = HourlyBase(
    rate=Decimal(20),
    monthly=Decimal(3400),
    divisor=Decimal(170),
    method=HourlyBaseMethod.MINIMO_TABELLARE,
    components=_PARTS,
)


def _rules(divisor: Decimal | None = None, *, monthly: bool = False) -> TimeSupplements:
    return TimeSupplements(
        hourly_base_yearly_payments=14,
        hourly_variants=HourlyVariants(
            shift_divisor=divisor, part_time_monthly=monthly, provenance=_RECORD
        ),
    )


def test_a_worker_on_shifts_has_the_divisor_of_the_shifts() -> None:
    """3,400 over 200 in place of 170."""
    base = on_shift(_BASE, _rules(Decimal(200)), in_shift=True)

    assert (base.rate, base.divisor) == (Decimal(17), Decimal(200))
    assert base.monthly == _BASE.monthly


@pytest.mark.parametrize(
    ("rules", "in_shift"),
    [
        pytest.param(_rules(Decimal(200)), False, id="off-shifts"),
        pytest.param(_rules(), True, id="no-shift-divisor"),
        pytest.param(TimeSupplements(), True, id="no-variants"),
        pytest.param(None, True, id="no-rules"),
    ],
)
def test_the_others_keep_their_divisor(
    rules: TimeSupplements | None, *, in_shift: bool
) -> None:
    """The base is unchanged."""
    assert on_shift(_BASE, rules, in_shift=in_shift) == _BASE


@pytest.mark.parametrize(
    ("monthly", "part_time", "added"),
    [
        pytest.param(True, True, (), id="part-time-on-the-month"),
        pytest.param(False, True, (566,), id="part-time-as-the-others"),
        pytest.param(True, False, (566,), id="full-time"),
    ],
)
def test_the_rateo_of_part_time_staff(
    added: tuple[int, ...], *, monthly: bool, part_time: bool
) -> None:
    """Two twelfths of 3,400, 566.67, unless the CCNL keeps them out."""
    found = rateo(_PARTS, _rules(monthly=monthly), part_time=part_time)
    assert tuple(int(v) for _, v in found) == added
