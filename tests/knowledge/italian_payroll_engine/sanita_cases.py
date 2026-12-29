"""Full payroll runs for the Comparto Sanità text cases, a nurse by default."""

from __future__ import annotations

from functools import partial

from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as metal_run

__all__ = ["run"]

#: A run of :func:`.federmeccanica_cases.run` under this CCNL.
run = partial(
    metal_run,
    ccnl="sanita-aran",
    level="PROFESSIONISTI",
    category=IMPIEGATO,
    roles=frozenset({"infermiere"}),
)
