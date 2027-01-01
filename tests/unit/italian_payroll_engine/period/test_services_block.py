"""A unit test that calculates a payslip fails, whatever it expects."""

from __future__ import annotations

import pytest

from italian_payroll_engine import PayrollEngine
from tests.integration.italian_payroll_engine.api.test_sickness_month_quota import (
    _METALMECCANICO,
    _run,
)
from tests.unit.conftest import PayslipInUnitTestError


def test_a_payslip_is_refused_in_a_unit_test() -> None:
    """The block reaches the engine and no expected exception hides it."""
    assert not issubclass(PayslipInUnitTestError, Exception)
    with pytest.raises(PayslipInUnitTestError, match="calculates no payslip"):
        _run(3, _METALMECCANICO)
    assert PayrollEngine.bundled().mode == "simulation"
