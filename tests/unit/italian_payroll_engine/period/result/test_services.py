"""Local chaining and benefit reporting rules of a period result."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.assurance.rule_source.services import (
    run_rule_sources,
    weakest_by_capability,
)
from italian_payroll_engine.assurance.ruleset.services import run_rulesets
from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.capability.registry.services import capability_report
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent, FringeEvent, WelfareEvent
from italian_payroll_engine.extra_month.progress.services import (
    run_extra_month_progress,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.irpef.results import TaxComputation, TaxLineItem
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.posting.services import RunCredits, RunPostings
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.result.services import (
    _benefits,
    _chainable,
    _closing,
    _input_issues,
    _result,
    assemble_result,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import RunAmounts, RunEvents
from italian_payroll_engine.reconciliation.validators import RunFacts
from italian_payroll_engine.run.models import PayrollRun, PayrollRunId, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.tax_credit.recovery.services import CarriedRecoveries
from italian_payroll_engine.tax_credit.somma_esente.services import SommaEsenteOutcome
from italian_payroll_engine.withholding.cap.debt.services import NetPayDebt
from italian_payroll_engine.withholding.cap.services import CappedWithholding
from tests.unit.italian_payroll_engine.period.result.builders import (
    bare_run,
    closing_postings,
    ivs_breakdown,
    rule_issue,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    ledger_entry,
    salary_item,
)

if TYPE_CHECKING:
    from italian_payroll_engine.balance.closing.services import RunOutcome
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext


def _context(
    month: int,
    *,
    start_month: int,
    domestic: bool = False,
    region: str | None = None,
    municipality: str | None = None,
    events: tuple[WorkEvent, ...] = (),
) -> RunContext:
    return build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 27),
            run=PayrollRun(
                RunKind.TERMINATION if month == 12 else RunKind.REGULAR, month, 2026
            ),
            ccnl_id="lavoro-domestico-convivente"
            if domestic
            else "commercio-confcommercio",
            level_code="A" if domestic else "4",
            employer=EmployerProfile(headcount=Headcount(1 if domestic else 20)),
            employment_period=EmploymentPeriod(
                date(2026, start_month, 1),
                date(2026, month, 27) if month == 12 else None,
            ),
            weekly_hours=WeeklyHours(Decimal(40)) if domestic else None,
            contributable_hours=ContributableHours(Decimal(100)) if domestic else None,
            opening_state=PeriodState.zero(),
            regione=region,
            comune_belfiore=municipality,
            events=events,
        ),
        bundled_repository(),
        bundled_policies(),
    )


@pytest.mark.parametrize(
    ("month", "start_month", "domestic", "region", "municipality", "chainable"),
    [
        (1, 1, False, None, None, True),
        (2, 1, False, "IT-45", "F257", False),
        (12, 12, False, None, "F257", False),
        (12, 12, False, "IT-45", None, False),
        (12, 12, False, "IT-45", "F257", True),
        (12, 12, True, None, None, True),
    ],
)
def test_only_complete_history_can_open_the_next_run(
    month: int,
    start_month: int,
    *,
    domestic: bool,
    region: str | None,
    municipality: str | None,
    chainable: bool,
) -> None:
    """Both residences are needed to chain an agent's conguaglio, not a regular run."""
    ctx = _context(
        month,
        start_month=start_month,
        domestic=domestic,
        region=region,
        municipality=municipality,
    )
    assert _chainable(ctx) is chainable


def test_benefits_value_is_not_their_taxable_base() -> None:
    """EUR 1,100 taxable fringe plus EUR 70 exempt welfare are both non-cash cost."""
    ctx = _context(
        1,
        start_month=1,
        events=(
            FringeEvent(date(2026, 1, 12), Decimal(1100)),
            WelfareEvent(date(2026, 1, 13), Decimal(70)),
        ),
    )
    events = RunEvents(*variable_events(ctx))
    benefits = _benefits(events, events.entries)
    # Art. 51 c. 3 TUIR and L. 207/2024: exceeding the EUR 1,000 threshold
    # makes the entire fringe taxable, not just the excess. Welfare stays out.
    assert benefits.value == benefits.employer_cost == 1170
    assert benefits.cash == 0
    assert benefits.inps_base == benefits.irpef_base == 1100


def test_assemble_unpaid_month_keeps_gross_but_not_cash_or_cost() -> None:
    """The salary and its full deduction stay visible but neither is paid."""
    ctx = _context(
        1,
        start_month=1,
        events=(
            AbsenceEvent(
                date(2026, 1, 1),
                Decimal(8),
                end_date=date(2026, 1, 31),
                working_days=27,
                suspends_accrual=True,
                no_pay_due=True,
            ),
        ),
    )
    events = RunEvents(*variable_events(ctx))
    # Level 4 from the 28 March 2024 agreement, p. 65. Art. 215 third
    # element is unresolved because the provincial element was not stated.
    salary = Decimal("1257.46") + Decimal("524.22")
    zero = Decimal(0)
    amounts = _PeriodAmounts(
        monthly_gross=salary,
        inps_employee=zero,
        inps_employer=zero,
        tfr=TfrAccrual(quota=zero),
        period_irpef=zero,
        period_tratt=zero,
        period_surtax=zero,
        period_taxable=zero,
        period_substitute_tax=zero,
        pdr_eligible=zero,
        projected_taxable=zero,
    )
    run = RunAmounts(
        amounts,
        ContributionBreakdown(zero, zero, ()),
        TaxComputation(
            zero,
            zero,
            zero,
            (
                TaxLineItem(
                    name="irpef_gross",
                    amount=zero,
                    rule_id="irpef_brackets",
                    fonte="art. 11 TUIR",
                ),
            ),
        ),
        None,
        None,
        None,
    )
    gross_item = salary_item("monthly_salary", salary).model_copy(
        update={"payment_date": ctx.payment.payment_date}
    )
    gross_entry = ledger_entry(
        gross_item.item_id, AccountKind.CASH_EARNINGS, salary
    ).model_copy(update={"payment_date": ctx.payment.payment_date})
    posted = RunPostings(
        amounts,
        (gross_item,),
        (gross_entry, *events.entries),
        CappedWithholding(amounts, WithholdingShortfall()),
    )
    decisions = (
        CalculationDecision(
            "base_salary",
            CalculationStatus.FINAL,
            "pay_chain_applied",
            "ccnl:base_salary",
            "2026",
            amount=salary,
        ),
        CalculationDecision(
            "absence",
            CalculationStatus.FINAL,
            "no_pay_due",
            "ccnl:absence_rules",
            "2026",
            amount=salary,
        ),
    )
    result = assemble_result(
        ctx,
        events,
        run,
        RunCredits(SommaEsenteOutcome(), CarriedRecoveries()),
        posted,
        decisions,
        "review-v1",
    )
    assert result.period_gross == result.unpaid_absence_deduction == salary
    assert result.period_net == result.period_employer_cost == 0
    assert result.bundle_version == "review-v1"
    assert tuple((d.capability, d.amount) for d in result.decisions) == (
        ("base_salary", salary),
        ("absence", salary),
    )
    assert result.pay_items == (gross_item, *events.items)
    assert result.closing_state.accrual.inps_base(2026).own == 0
    assert result.closing_state.cash.earnings.gross == salary
    assert result.closing_state.cash.payments == (ctx.payment,)
    assert [
        (line.name, line.amount, line.fonte)
        for line in result.tax_computation.components
    ] == [
        ("irpef_gross", zero, "art. 11 TUIR"),
    ]
    assert [
        (issue.fact, issue.blocks)
        for issue in result.issues
        if issue.code == "provincial_pay_element_unknown"
    ] == [
        ("provincial_pay_element", True),
    ]


_MODULE = "italian_payroll_engine.period.result.services"


def test_the_closing_state_takes_each_figure_from_its_own_step(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """INPS base the pay chain plus EUR 100 of events; additional IVS 3 + 4 = 7."""
    omitted = (PayrollRunId(2026, 1, RunKind.REGULAR, 1),)
    # A February run that opens without January cannot be chained.
    ctx = _context(2, start_month=1)
    ctx = replace(ctx, request=replace(ctx.request, uncovered_runs=omitted))
    events = RunEvents(*variable_events(ctx))
    events = replace(
        events,
        totals=replace(
            events.totals,
            inps_base=Decimal(100),
            tfr_advances=("advance",),  # type: ignore[arg-type]
            insurer_ratei="insurer",  # type: ignore[arg-type]
        ),
    )
    run = bare_run(events)[0]
    shortfall = WithholdingShortfall(irpef=Decimal(5))
    posted, recoveries = closing_postings(shortfall)
    run = replace(run, contribution_breakdown=ivs_breakdown())
    run = replace(run, recovery_plan="plan")  # type: ignore[arg-type]
    for name in ("entry_absences", "notice_spans", "run_windows"):
        monkeypatch.setattr(
            f"{_MODULE}.{name}", lambda seen, name=name: (name, seen is ctx)
        )
    monkeypatch.setattr(f"{_MODULE}.recorded_ratei", lambda *args: args)
    closed: list[tuple[object, RunOutcome]] = []
    monkeypatch.setattr(f"{_MODULE}.closing_state", lambda *args: closed.append(args))
    _closing(ctx, events, run, recoveries, posted)  # type: ignore[arg-type]
    ((opening, outcome),) = closed
    assert opening is ctx.opening
    expected = {
        "tax_year": ctx.fiscal_year,
        "conguaglio": ctx.takes_last_slot,
        "payment": ctx.payment,
        "entries": ("entry",),
        "period_inps_base": run.inps_base(ctx.monthly_gross + 100),
        "amounts": "amounts",
        "events": events.totals,
        "somma_esente": "somma",
        "recovery_plan": "plan",
        "carried": "carried",
        "shortfall": shortfall,
        "deferred": "deferred",
        "personal_withholdings": "withheld",
        "form730": "form730",
        "additional_ivs": Decimal(7),
        "history_known": False,
        "employment_spells": ctx.employment_spells,
        "entry_absences": ("entry_absences", True),
        "uncomputed": omitted,
        "windows": (ctx, ("run_windows", True), "insurer"),
        "notice_spans": ("notice_spans", True),
        "tfr_advances": ("advance",),
        "net_pay_debt": Decimal(9),
    }
    assert {name: getattr(outcome, name) for name in expected} == expected
    assert outcome.period_inps_base > ctx.monthly_gross
    run = replace(run, contribution_breakdown=ivs_breakdown(extra=False))
    _closing(ctx, events, run, recoveries, posted)  # type: ignore[arg-type]
    assert isinstance(closed[-1][1].additional_ivs, Decimal)


def test_input_issues_are_asked_with_the_facts_of_the_run(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Each check reads its own facts; the INPS base adds the EUR 100 of events."""
    ctx = _context(1, start_month=1)
    ctx = replace(ctx, worker_category=WorkerCategory.IMPIEGATO)
    events = RunEvents(*variable_events(ctx))
    events = replace(events, totals=replace(events.totals, inps_base=Decimal(100)))
    run, _, _ = bare_run(events)
    floor = SimpleNamespace(raise_to_minimum=lambda actual: actual)
    ceiling = SimpleNamespace(issue=lambda: rule_issue("ivs"))
    run = replace(run, ivs_ceiling=ceiling)  # type: ignore[arg-type]
    run = replace(run, minimum_base=floor)  # type: ignore[arg-type]
    seen: dict[str, tuple[object, ...]] = {}

    def fake(name: str, result: object) -> None:
        def check(*args: object) -> object:
            seen[name] = args
            return result

        monkeypatch.setattr(f"{_MODULE}.{name}", check)

    fake("pay_category_issue", rule_issue("pay_category"))
    fake("category_rate_issue", None)
    fake("minimum_base_issues", (rule_issue("minimum"),))
    fake("other_employers_issue", None)
    fake("settlement_issues", (rule_issue("settlement"),))
    fake("renewal_minimum", SimpleNamespace(issues=(rule_issue("renewal"),)))
    codes = [issue.code for issue in _input_issues(ctx, events, run)]
    assert codes[0] == "pay_category"
    assert codes.index("minimum") < codes.index("ivs") < codes.index("settlement")
    assert codes.index("settlement") < codes.index("renewal")
    request, contract = ctx.request, ctx.contract
    assert seen == {
        "pay_category_issue": (contract.ccnl, ctx.worker_category),
        "category_rate_issue": (
            contract.year_rules,
            request.contract_type,
            ctx.worker_category,
        ),
        "minimum_base_issues": (ctx, floor),
        "other_employers_issue": (ctx, run.inps_base(ctx.monthly_gross + 100)),
        "settlement_issues": (request, contract.ccnl, ctx.settlements),
        "renewal_minimum": (ctx,),
    }
    run = replace(run, ivs_ceiling=None)
    fake("renewal_minimum", None)
    codes = [issue.code for issue in _input_issues(ctx, events, run)]
    assert "ivs" not in codes
    assert "renewal" not in codes


@pytest.mark.parametrize("occupational", [True, False])
def test_the_result_carries_each_part_of_the_run(
    monkeypatch: pytest.MonkeyPatch, *, occupational: bool
) -> None:
    """Paid in 2027, the TUIR references read as the D.Lgs. 117/2026 ones."""
    ctx = _context(1, start_month=1)
    request = replace(ctx.request, payment_date=date(2027, 1, 15))
    ctx = replace(ctx, request=request)
    events = RunEvents(*variable_events(ctx))
    events = replace(
        events, totals=replace(events.totals, issues=(rule_issue("of_event"),))
    )
    run, posted, recoveries = bare_run(events)
    posted = replace(
        posted, net_pay_debt=NetPayDebt(residual=Decimal(9), carried=Decimal(4))
    )
    fund = SimpleNamespace(tfr_employer=True) if occupational else None
    costs: list[object] = []
    reports: list[tuple[object, ...]] = []

    def cost(
        _entries: object, *, recovered: Decimal, occupational_tfr: bool = False
    ) -> Decimal:
        costs.append((recovered, occupational_tfr))
        return Decimal(11)

    def report(*args: object) -> object:
        reports.append(args)
        return capability_report(*args)  # type: ignore[arg-type]

    monkeypatch.setattr(f"{_MODULE}.occupational_fund", lambda _ctx: fund)
    monkeypatch.setattr(f"{_MODULE}.employer_cost", cost)
    monkeypatch.setattr(f"{_MODULE}.recovered_advances", lambda *_, **__: Decimal(3))
    monkeypatch.setattr(f"{_MODULE}.capability_report", report)
    monkeypatch.setattr(
        f"{_MODULE}.run_limitations",
        lambda _ctx, _report, _events, issues: (("limit",), issues),
    )
    result = _result(ctx, events, run, recoveries, posted, (), "v1")
    sources = run_rule_sources(ctx, (), events.totals.executed_features)
    assert costs == [(3, occupational)]
    assert result.recovered_advances == 3
    assert reports[0][4:] == (ctx.fiscal_year, weakest_by_capability(sources))
    assert result.payment_date == date(2027, 1, 15)
    assert result.run == ctx.request.run is not None
    assert result.period_employer_cost == 11
    assert result.net_pay_debt == 9
    assert result.capability_report == capability_report(*reports[0])  # type: ignore[arg-type]
    assert result.benefit_breakdown == _benefits(events, posted.entries)
    assert result.rulesets == run_rulesets(ctx, sources) != ()
    assert [*map(str, result.limitations)] == ["limit"]
    assert result.extra_months == run_extra_month_progress(ctx) != ()
    (line,) = result.tax_computation.components
    assert "D.Lgs. 117/2026" in line.fonte
    (issue,) = (i for i in result.issues if i.code == "of_event")
    assert "D.Lgs. 117/2026" in issue.message


def test_the_result_is_checked_against_the_facts_of_the_run(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The invariants get the opening state and the facts the run was paid with."""
    ctx = _context(1, start_month=1)
    events = RunEvents(*variable_events(ctx))
    run, posted, recoveries = bare_run(events)
    ceiling = SimpleNamespace(applies=True, issue=lambda: None)
    run = replace(run, ivs_ceiling=ceiling)  # type: ignore[arg-type]
    checked: list[tuple[object, ...]] = []
    monkeypatch.setattr(f"{_MODULE}.check_period", lambda *args: checked.append(args))
    result = assemble_result(ctx, events, run, recoveries, posted, (), None)
    ((passed, opening, facts),) = checked
    assert passed is result
    assert opening is ctx.opening
    inps = ctx.contract.year_rules.inps
    assert inps is not None
    assert isinstance(facts, RunFacts)
    assert facts.ivs_ceiling == inps.ceiling is not None
    assert facts.pdr_cap == ctx.var_pay_rules.pdr.max_amount
    assert facts.projected_taxable == 123
    assert facts.withholding_agent is True


@pytest.mark.parametrize(
    ("public", "exempt", "own"),
    [
        (False, None, False),
        (False, False, False),
        (False, True, True),
        (True, None, True),
    ],
)
def test_who_bears_the_family_allowance(
    monkeypatch: pytest.MonkeyPatch, *, public: bool, exempt: bool | None, own: bool
) -> None:
    """A public body, or an employer out of the CUAF, pays its own treatment."""
    ctx = _context(1, start_month=1)
    employer = replace(ctx.request.employer, cuaf_exemption=exempt)
    ctx = replace(ctx, request=replace(ctx.request, employer=employer))
    events = RunEvents(*variable_events(ctx))
    run, posted, recoveries = bare_run(events)
    asked: list[tuple[object, ...]] = []

    def recovered(*args: object, own_family_allowance: bool) -> Decimal:
        asked.append((*args, own_family_allowance))
        return Decimal(0)

    payer = object() if public else None
    monkeypatch.setattr(f"{_MODULE}.public_payer", lambda _ctx: payer)
    monkeypatch.setattr(f"{_MODULE}.recovered_advances", recovered)
    _result(ctx, events, run, recoveries, posted, (), None)
    assert asked == [(posted.entries, ctx.resolver, ctx.policy_context, own)]
