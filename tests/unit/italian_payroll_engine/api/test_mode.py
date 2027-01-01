"""The engine reports the payability policy it was created with."""

from __future__ import annotations

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.assurance.policies import EngineMode


@pytest.mark.parametrize("mode", list(EngineMode))
def test_the_mode_is_the_one_the_engine_was_created_with(mode: EngineMode) -> None:
    """Each of the two policies is reported back."""
    assert PayrollEngine.bundled(mode=mode.value).mode is mode
