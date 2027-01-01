"""Facts of a competence year plan that no payslip would carry."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from functools import partial

from italian_payroll_engine import PayrollRun, PeriodFacts
from italian_payroll_engine.year.competence.run.validators import (
    reject_facts_of_unpaid_runs,
    reject_unknown_runs,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.mutation.italian_payroll_engine.refusals import assert_refused

_PLAN = year(commercio_l4())
_RUNS = tuple(PayrollRun.regular(2026, month) for month in (1, 2, 3, 4))


def test_a_run_the_year_does_not_have_is_named_with_those_it_has() -> None:
    """April is not among the runs of January and February."""
    plan = replace(_PLAN, periods={4: PeriodFacts()})

    assert_refused(
        partial(reject_unknown_runs, plan, _RUNS[:2]),
        "periods names ['2026-04-regular'], not a run of 2026 for this calendar "
        "and employment (runs: ['2026-01-regular', '2026-02-regular'])",
        "CompetenceYearPlan.periods",
        "tax_year",
    )


def test_facts_of_a_run_left_unpaid_go_on_the_last_one_paid() -> None:
    """Of three runs paid, the third takes the facts of April."""
    plan = replace(_PLAN, periods={4: PeriodFacts()})

    assert_refused(
        partial(reject_facts_of_unpaid_runs, plan, _RUNS, _RUNS[:3], date(2026, 3, 31)),
        "periods names ['2026-04-regular'], not paid: the contractual payment "
        "falls after the termination on 2026-03-31, so 2026-03-regular settles "
        "its ratei; put the facts on 2026-03-regular",
        "CompetenceYearPlan.periods",
        "tax_year",
    )
