"""Facts used to select limitations for a real payroll run."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.agreement.coverage.models import CoverageNote
from italian_payroll_engine.agreement.types import NoteKind
from italian_payroll_engine.assurance.limitation.services import (
    limitation_facts,
    run_limitations,
)
from italian_payroll_engine.capability.results import CapabilityReport, CapabilityScope
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.limitation.models import (
    LimitationScope,
    MonetaryImpact,
    NoteLimitation,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.context.services import RunContext
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource


def _context() -> RunContext:
    """Build a real run with known scope facts.

    Returns:
        The normalized payroll context.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50), subsector="general"),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2020, 3, 1)),
        seniority=SeniorityFact.since(
            date(2020, 3, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        legacy_pay_element=True,
        roles=frozenset({"keeper"}),
    )
    return build_context(request, bundled_repository(), bundled_policies())


def test_scope_facts_preserve_run_identity() -> None:
    """The CCNL, level, category, contract and run identify the scope."""
    facts = limitation_facts(_context(), CapabilityReport.empty(2026))
    assert facts.ccnl_id == "metalmeccanico-federmeccanica"
    assert facts.level_code == "C3"
    assert facts.worker_category == "impiegato"
    assert facts.contract_type == "permanent"
    assert facts.run_kind == "regular"


def test_scope_facts_preserve_employer_and_employment() -> None:
    """Employer and employment facts are carried into scope matching."""
    facts = limitation_facts(_context(), CapabilityReport.empty(2026))
    assert facts.headcount == 50
    assert facts.subsector == "general"
    assert facts.hired_on == date(2020, 3, 1)
    assert facts.legacy_pay_element is True
    assert facts.roles == frozenset({"keeper"})


def test_scope_facts_age_seniority_to_competence() -> None:
    """March 2020 to March 2026 is 72 completed months."""
    facts = limitation_facts(_context(), CapabilityReport.empty(2026))
    assert facts.seniority_months == 72


def _events() -> _EventTotals:
    """Return an event total with no paid events.

    Returns:
        Empty event totals.
    """
    zero = Decimal(0)
    return _EventTotals(zero, zero, zero, zero, zero, zero, zero)


def test_provisional_tax_path_selects_engine_limitation() -> None:
    """A provisional tax ruleset is traversed even without a partial-year fund."""
    ctx = _context()
    rules = ctx.contract.year_rules
    assert rules.ruleset is not None
    provisional = rules.ruleset.model_copy(update={"provisional": True})
    year_rules = rules.model_copy(update={"ruleset": provisional})
    ctx = replace(ctx, contract=replace(ctx.contract, year_rules=year_rules))
    report = CapabilityReport(2026, (), scope={"irpef": CapabilityScope.APPLICABLE})
    limitations, _ = run_limitations(ctx, report, _events(), ())
    assert "provisional_ruleset" in {item.id for item in limitations}


def test_unstated_roles_prompt_for_scope() -> None:
    """A role-scoped limitation asks for roles only when they were unstated."""
    ctx = _context()
    note = CoverageNote(
        kind=NoteKind.SIMPLIFICATION,
        text="A role has a different rate.",
        capability="base_salary",
        monetary_impact=MonetaryImpact.YES,
        limitation=NoteLimitation(
            variant="role_rate",
            remediation="Model the role rate.",
            applies_when=LimitationScope(roles=frozenset({"keeper"})),
        ),
    )
    ccnl = ctx.contract.ccnl
    coverage = ccnl.coverage.model_copy(update={"notes": (note,)})
    ccnl = ccnl.model_copy(update={"coverage": coverage})
    ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))
    ctx = replace(ctx, request=replace(ctx.request, roles=None))
    report = CapabilityReport(
        2026, (), scope={"base_salary": CapabilityScope.APPLICABLE}
    )
    _, issues = run_limitations(ctx, report, _events(), ())
    assert any(issue.fact == "roles" for issue in issues)
    stated = replace(ctx, request=replace(ctx.request, roles=frozenset()))
    _, issues = run_limitations(stated, report, _events(), ())
    assert not any(issue.fact == "roles" for issue in issues)


def test_unknown_category_remains_unknown() -> None:
    """An unresolved category is not converted into the string 'None'."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="tessile-moda-artigianato-confartigianato",
        level_code="1",
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    assert ctx.worker_category is None
    assert limitation_facts(ctx, CapabilityReport.empty(2026)).worker_category is None
