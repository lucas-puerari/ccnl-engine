"""Full payroll runs for the Unionmeccanica-Confapi text cases, level 5."""

from __future__ import annotations

from functools import partial

from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as metal_run

__all__ = ["run"]

#: A run of :func:`.federmeccanica_cases.run` under this CCNL, at level 5.
run = partial(metal_run, ccnl="metalmeccanico-confapi", level="5")
