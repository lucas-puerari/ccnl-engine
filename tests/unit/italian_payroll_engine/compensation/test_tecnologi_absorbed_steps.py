"""Direct cases for optional seniority absorption and its cutoffs."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.step.rules import step_increase
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource


def test_step_increase_optional_and_boundaries() -> None:
    """The new 2027 first step is EUR 367.35; other CCNLs default off."""
    ccnl = load_ccnl("universita-tecnologi-aran")
    fact = SeniorityFact.since(date(2020, 3, 1), SenioritySource.EMPLOYER_RECORDS)
    grant = date(2026, 2, 25)
    march = date(2026, 3, 1)
    january = date(2027, 1, 1)
    assert step_increase(ccnl, "TECNOLOGO", fact, grant, january) == Decimal("367.35")
    assert step_increase(ccnl, "TECNOLOGO", fact, grant, march) == 0
    assert step_increase(ccnl, "TECNOLOGO", fact, grant, grant) == 0
    assert step_increase(ccnl, "TECNOLOGO", None, grant, january) == 0
    assert (
        step_increase(load_ccnl("universita-aran"), "FUNZIONARI", fact, grant, january)
        == 0
    )
    old = SeniorityFact.since(date(2010, 3, 1), SenioritySource.EMPLOYER_RECORDS)
    assert step_increase(ccnl, "TECNOLOGO", old, grant, january) == 0
    delayed = SeniorityFact(
        months=0, as_of=fact.as_of, source=fact.source, step_months_adjustment=-12
    )
    assert step_increase(ccnl, "TECNOLOGO", delayed, grant, january) == 0
    increments = ccnl.parameters.seniority_increments.model_copy(
        update={"effective_from": None}
    )
    parameters = ccnl.parameters.model_copy(update={"seniority_increments": increments})
    ordinary = ccnl.model_copy(update={"parameters": parameters})
    assert step_increase(ordinary, "TECNOLOGO", fact, grant, january) == Decimal(
        "367.35"
    )
