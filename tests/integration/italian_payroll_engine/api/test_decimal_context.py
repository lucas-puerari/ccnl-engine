"""Results do not depend on the caller's decimal context.

A host may lower the precision or change the rounding of its thread
context for its own reasons; the engine computes in a fixed context, so the
same request returns the same amounts.
"""

from __future__ import annotations

import ast
import json
from datetime import date
from decimal import (
    ROUND_DOWN,
    ROUND_UP,
    Clamped,
    Context,
    Decimal,
    Inexact,
    Rounded,
    localcontext,
)
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
    TaxYearPlan,
)
from italian_payroll_engine.comparison.totals.models import read_total
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FamilyComposition,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.interchange.result.serializers import result_to_json
from italian_payroll_engine.results import compare_totals

if TYPE_CHECKING:
    from italian_payroll_engine import CompetenceYearResult, TaxYearResult

_HIRED = date(2026, 1, 1)
_SOURCE_DIR = Path(__file__).parents[4] / "src" / "italian_payroll_engine"


def _plan(
    ccnl_id: str, level_code: str, hours: ContributableHours | None
) -> CompetenceYearPlan:
    return CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id=ccnl_id,
            level_code=level_code,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            weekly_hours=WeeklyHours(Decimal(25)),
        ),
        employer=EmployerProfile(headcount=Headcount(60)),
        default_facts=PeriodFacts(
            regione="IT-25",
            comune_belfiore="F205",
            family_composition=FamilyComposition(),
            contributable_hours=hours,
        ),
    )


def test_hostile_context_changes_no_amount() -> None:
    """A part-time year under a 6-digit, round-down context equals the default."""
    engine = PayrollEngine.bundled()
    for ccnl_id, level, hours in (
        ("chimica-farmaceutica-federchimica", "D1", None),
        ("lavoro-domestico-non-convivente", "B", ContributableHours(Decimal(108))),
    ):
        plan = _plan(ccnl_id, level, hours)
        expected = engine.calculate_competence_year(plan)
        with localcontext(Context(prec=6, rounding=ROUND_DOWN)):
            hostile = engine.calculate_competence_year(plan)
        assert hostile == expected
        assert hostile.annual_net == expected.annual_net


#: Contexts a host may run in: few digits and a truncating rounding, or
#: traps on every rounding and lower-case exponents.
_HOSTILE = (
    Context(prec=5, rounding=ROUND_DOWN),
    Context(prec=3, rounding=ROUND_UP, capitals=0),
    Context(prec=6, traps=[Inexact, Rounded, Clamped], capitals=0),
)


def _totals(result: CompetenceYearResult | TaxYearResult) -> dict[str, object]:
    """Read every public total a year and its runs compute when read.

    Returns:
        Each total and JSON export by name.
    """
    totals: dict[str, object] = {
        "annual_gross": result.annual_gross,
        "annual_net": result.annual_net,
        "annual_employer_cost": result.annual_employer_cost,
        "remittance_summary": result.remittance_summary(),
        "json": result_to_json(result),
    }
    for index, run in enumerate(result.period_results):
        totals[f"{index}.paid_gross"] = run.paid_gross
        totals[f"{index}.payslip_lines"] = run.payslip_lines()
        totals[f"{index}.progressives"] = run.progressives
        totals[f"{index}.remittance_summary"] = run.remittance_summary()
        totals[f"{index}.json"] = result_to_json(run)
        totals[f"{index}.leave_balances"] = [
            (b.accrued, b.taken, b.residual_twelfths, b.residual, b.paid)
            for b in run.leave_balances
        ]
    return totals


@cache
def _years() -> tuple[CompetenceYearResult | TaxYearResult, ...]:
    """Compute the competence year and the tax year 2026 in the default context.

    Returns:
        Both results of a full-time Commercio level 4.
    """
    engine = PayrollEngine.bundled()
    plan = _plan("commercio-confcommercio", "4", None)
    return (
        engine.calculate_competence_year(plan),
        engine.calculate_tax_year(TaxYearPlan(tax_year=2026, competence_years=(plan,))),
    )


@pytest.mark.parametrize("hostile", _HOSTILE)
def test_totals_read_in_a_hostile_context_keep_every_cent(hostile: Context) -> None:
    """Totals and JSON read under the caller's context equal the default.

    The years are computed in the default context and read in ``hostile``:
    the totals are derived when read, after the facade left its context.
    """
    for result in _years():
        expected = _totals(result)
        with localcontext(hostile) as caller:
            observed = _totals(result)
            assert caller.prec == hostile.prec
        assert observed == expected
        derived = json.loads(str(observed["json"]))["derived"]
        assert derived["annual_net"] == {"$decimal": str(result.annual_net)}
        assert str(result.annual_net) == f"{result.annual_net:.2f}"


def test_every_quantize_states_its_rounding() -> None:
    """No ``quantize`` in the package falls back on the context rounding.

    The fixed context covers the facade; a ``quantize`` reached from an input
    constructor or a loader runs in the caller's context instead.
    """
    bare = [
        f"{path.relative_to(_SOURCE_DIR)}:{node.lineno}"
        for path in sorted(_SOURCE_DIR.rglob("*.py"))
        for node in ast.walk(ast.parse(path.read_text("utf-8")))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "quantize"
        and len(node.args) < 2
        and not any(keyword.arg == "rounding" for keyword in node.keywords)
    ]
    assert bare == []


#: The caller contexts a comparison must ignore: the precision of the review
#: case, the default one with another rounding, and a trap on every inexact
#: operation.
_COMPARISON_CONTEXTS = (
    Context(prec=4),
    Context(prec=28, rounding=ROUND_DOWN),
    Context(prec=28, traps=[Inexact]),
    *_HOSTILE,
)


@pytest.mark.parametrize("caller", _COMPARISON_CONTEXTS)
def test_a_comparison_ignores_the_callers_context(caller: Context) -> None:
    """46 cents off on the base salary stay 46 cents off, whatever the context.

    A precision of 4 digits would round 1,257.46 to 1,257 and read a match.
    """
    run = _years()[0].period_results[0]
    engine = read_total(run, "base_salary")
    payslip = engine - Decimal("0.46")
    ledger = read_total(run, "employee_contributions")
    with localcontext(caller):
        comparison = compare_totals(
            run,
            {"base_salary": payslip, "employee_contributions": ledger},
            tolerance=Decimal("0.01"),
        )
        read = read_total(run, "base_salary")
    assert read == engine
    (base, contributions) = comparison.differences
    assert base.engine == engine
    assert base.difference == Decimal("0.46")
    assert not base.within_tolerance
    assert contributions.difference == 0
    assert not comparison.matches
