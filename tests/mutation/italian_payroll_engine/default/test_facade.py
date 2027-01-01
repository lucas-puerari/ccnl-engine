"""The facts of a run, asked through the engine."""

from __future__ import annotations

from decimal import localcontext

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.default.services import required_facts
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

_ENGINE = PayrollEngine.bundled(mode=EngineMode.OPERATIONAL)


def test_the_facts_are_those_of_the_run_the_engine_computes() -> None:
    """Whatever the digits of the caller's decimals."""
    run = period(commercio_l4(), 3)
    expected = required_facts(run, _ENGINE.calculate_period(run))

    with localcontext(prec=3):
        facts = _ENGINE.required_facts(run)

    assert facts
    assert facts == expected
