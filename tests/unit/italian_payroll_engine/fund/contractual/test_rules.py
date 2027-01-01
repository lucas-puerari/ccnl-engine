"""The contractual fund contribution of one run, and what it read.

A clause of 10.00 a month at level 4, 2.00 more for a worker not enrolled
voluntarily, 0.50 an ordinary hour for the operai (0.30 for an
apprentice).  Each run reports the amount with the series and the key of
the clause it read, so the decision and the limitation name them.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.fund.contractual import rules as contractual
from italian_payroll_engine.fund.contractual.deferral.models import ContributionDeferral
from italian_payroll_engine.fund.contractual.models import (
    EARLIER_HOURS_UNKNOWN,
    FEATURE,
)
from italian_payroll_engine.fund.contractual.rules import (
    PARTIAL_VARIANT,
    ContractualRun,
    _by_category,
    contractual_rules,
    contractual_run,
)
from italian_payroll_engine.fund.models import ContractualFundContribution
from italian_payroll_engine.pension_fund.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("slug", "level", "category", "changes"),
    [
        (
            "edilizia-ance-impiegati",
            "3",
            WorkerCategory.IMPIEGATO,
            {"categories": (WorkerCategory.QUADRO,)},
        ),
        (
            "edilizia-ance-impiegati",
            "3",
            WorkerCategory.IMPIEGATO,
            {"monthly_by_level": {}},
        ),
        ("edilizia-ance", "1", WorkerCategory.OPERAIO, {"hourly_by_level": {}}),
    ],
    ids=[
        "category-unpriced",
        "level-without-monthly-rate",
        "level-without-hourly-rate",
    ],
)
def test_a_missing_contractual_rate_is_not_a_zero_rate(
    slug: str, level: str, category: WorkerCategory, changes: dict[str, object]
) -> None:
    """An incomplete fund table leaves no charge and a blocker, not a priced zero."""
    request = PeriodCalculationRequest(
        ccnl_id=slug,
        level_code=level,
        category=category,
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        employer=EmployerProfile(headcount=Headcount(20)),
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
        paid_into_fund_before=True,
        ordinary_hours_worked=ContributableHours(Decimal(160))
        if category is WorkerCategory.OPERAIO
        else None,
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    original = ctx.contract.ccnl.parameters.contractual_fund_contribution
    assert original is not None
    assert contractual_run(ctx).amount > 0
    spec = ContractualFundContribution.model_validate({
        **original.model_dump(),
        **changes,
    })

    found = _by_category(spec, ctx, extra=False)

    assert (found.amount, found.series) == (Decimal(0), None)
    assert found.issue is not None
    assert (found.issue.code, found.issue.blocks) == (
        "contractual_fund_not_computed",
        True,
    )
    assert "the amounts shown leave it out" in found.issue.message


def _series(amount: str) -> TimeSeries:
    return cast("TimeSeries", SimpleNamespace(value_at=lambda _: Decimal(amount)))


_MONTHLY, _NOT_ENROLLED = _series("10.00"), _series("2.00")
_HOURLY, _APPRENTICE_HOURLY = _series("0.50"), _series("0.30")
_OWNER = RuleProvenance.model_validate({"status": "missing", "note": "Owner"})
_OVERRIDE = RuleProvenance.model_validate({"status": "missing", "note": "Period"})


def _spec(**fields: object) -> ContractualFundContribution:
    values: dict[str, object] = {
        "extra_months": False,
        "categories": None,
        "hourly_categories": None,
        "monthly_by_level": {"4": _MONTHLY},
        "not_enrolled_monthly": _NOT_ENROLLED,
        "apprentice_monthly": None,
        "hourly_by_level": {"4": _HOURLY},
        "apprentice_hourly": _APPRENTICE_HOURLY,
        "minimum_days_in_month": None,
        "whole_in_partial_month": False,
        "part_time_proportional": None,
        "deferral": None,
        "permanent_only": False,
        "provenance": _OWNER,
    }
    values.update(fields)
    return cast("ContractualFundContribution", SimpleNamespace(**values))


def _ctx(
    spec: ContractualFundContribution,
    *,
    kind: RunKind = RunKind.REGULAR,
    contract: object | None = None,
    category: WorkerCategory | None = WorkerCategory.IMPIEGATO,
    hours: Decimal | None = None,
    partial: bool = False,
    weekly: int | None = None,
    full: int | None = 40,
    months: int | None = 6,
    hired: date | None = None,
) -> RunContext:
    request = SimpleNamespace(
        contract_type=contract or Permanent(),
        pension_fund=NoPensionFund(),
        employment_period=None
        if hired is None
        else SimpleNamespace(started_on=hired, ended_on=None),
        period_id=SimpleNamespace(year=2026, month=3),
        paid_into_fund_before=False,
        earlier_ordinary_hours=None,
        weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=None if full is None else WeeklyHours(Decimal(full)),
        ordinary_hours_worked=None if hours is None else SimpleNamespace(value=hours),
    )
    contract_ = SimpleNamespace(
        ccnl=SimpleNamespace(
            parameters=SimpleNamespace(contractual_fund_contribution=spec),
            meta=SimpleNamespace(ccnl_id="ccnl"),
        ),
        level=SimpleNamespace(code="4"),
        tctx=SimpleNamespace(competence=date(2026, 3, 1)),
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=contract_,
            request=request,
            run_kind=kind,
            worker_category=category,
            proration=SimpleNamespace(posts_pay=True, partial=partial),
            accrual=None if months is None else SimpleNamespace(months=months),
            settlements=(),
        ),
    )


@pytest.mark.parametrize(
    ("hire_day", "weekly", "amount"),
    [
        (18, 40, "0"),
        (17, 40, "13.00"),
        (16, 40, "13.00"),
        (16, 20, "6.50"),
    ],
)
def test_ance_monthly_contribution_needs_fifteen_days_and_scales_to_the_week(
    hire_day: int,
    weekly: int,
    amount: str,
) -> None:
    """Prevedi level 3: €13.00 for at least 15 days, halved at 20/40 hours."""
    request = PeriodCalculationRequest(
        ccnl_id="edilizia-ance-impiegati",
        level_code="3",
        category=WorkerCategory.IMPIEGATO,
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        employer=EmployerProfile(headcount=Headcount(20)),
        employment_period=EmploymentPeriod(date(2026, 3, hire_day)),
        paid_into_fund_before=True,
        weekly_hours=WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        pension_fund=NoPensionFund(),
    )
    result = contractual_run(
        build_context(request, bundled_repository(), bundled_policies())
    )
    assert result.amount == Decimal(amount)
    assert result.key == "3"
    assert result.issue is None


@pytest.mark.parametrize(
    ("permanent", "enrolled", "extra", "amount"),
    [
        (True, False, False, "15"),
        (False, False, False, "0"),
        (True, True, False, "5"),
        (False, True, False, "5"),
        (True, False, True, "0"),
    ],
)
def test_previambiente_adds_the_nonmember_contribution_only_to_covered_months(
    *,
    permanent: bool,
    enrolled: bool,
    extra: bool,
    amount: str,
) -> None:
    """Art. 65 cc. 11 and 13: €5 for members, plus €10 for contractual enrolment."""
    request = PeriodCalculationRequest(
        ccnl_id="igiene-ambientale-utilitalia",
        level_code="Q",
        category=WorkerCategory.QUADRO,
        period_id=PeriodId(2026, 12),
        payment_date=date(2026, 12, 21),
        employer=EmployerProfile(headcount=Headcount(20)),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        run=PayrollRun.thirteenth(2026, 12) if extra else PayrollRun.regular(2026, 12),
        contract_type=Permanent() if permanent else FixedTerm(renewals=0),
        pension_fund=PensionFundEnrolment(
            "PREVIAMBIENTE", Decimal("0.013"), tfr_to_fund=True
        )
        if enrolled
        else NoPensionFund(),
    )
    result = contractual_run(
        build_context(request, bundled_repository(), bundled_policies())
    )
    assert result.amount == Decimal(amount)
    assert result.issue is None
    if enrolled:
        assert result.not_enrolled is None


@pytest.mark.parametrize(
    "category", [None, WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO]
)
def test_ance_level_seven_needs_the_category_for_the_monthly_table(
    category: WorkerCategory | None,
) -> None:
    """The level 7 monthly contribution is €20 only for a stated covered category."""
    request = PeriodCalculationRequest(
        ccnl_id="edilizia-ance-impiegati",
        level_code="7",
        category=category,
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        employer=EmployerProfile(headcount=Headcount(20)),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        pension_fund=NoPensionFund(),
    )
    result = contractual_run(
        build_context(request, bundled_repository(), bundled_policies())
    )
    if category is None:
        assert result.amount == Decimal(0)
        assert result.issue is not None
        assert result.issue.code == "contractual_fund_category_unknown"
        assert result.issue.fact == "category"
        assert result.issue.blocks
        assert "state Employment.category" in result.issue.message
    else:
        assert result.issue is None
        assert result.amount == Decimal(20)
        assert result.key == "7"


def test_a_month_reads_the_level_and_the_amount_not_enrolled() -> None:
    """10.00 of the level and 2.00 for a worker not enrolled."""
    assert contractual_run(_ctx(_spec())) == ContractualRun(
        Decimal("12.00"), _MONTHLY, key="4", not_enrolled=_NOT_ENROLLED
    )


@pytest.mark.parametrize(("months", "amount"), [(6, 6), (None, 0)])
def test_an_extra_month_pays_its_ratei_of_the_clause(
    months: int | None, amount: int
) -> None:
    """Six of twelve ratei of €12 give €6; absent accrual owes zero."""
    ctx = _ctx(_spec(extra_months=True), kind=RunKind.THIRTEENTH, months=months)
    assert contractual_run(ctx) == ContractualRun(
        Decimal(amount), _MONTHLY, key="4", not_enrolled=_NOT_ENROLLED
    )


def test_an_apprentice_operaio_pays_by_the_hour_of_the_apprentices() -> None:
    """100.4 hours at 0.30: 30 to the euro, under the apprentice key."""
    ctx = _ctx(
        _spec(hourly_categories=frozenset({WorkerCategory.OPERAIO})),
        contract=Apprentice(12),
        category=WorkerCategory.OPERAIO,
        hours=Decimal("100.4"),
    )
    assert contractual_run(ctx) == ContractualRun(
        Decimal(30), _APPRENTICE_HOURLY, key="hourly[apprentice]"
    )


def test_an_operaio_without_hours_names_the_clause_and_the_fact() -> None:
    """No ordinary hours stated: nothing owed, the hourly clause named."""
    ctx = _ctx(
        _spec(hourly_categories=frozenset({WorkerCategory.OPERAIO})),
        category=WorkerCategory.OPERAIO,
    )
    run = contractual_run(ctx)
    assert (run.amount, run.series, run.key) == (Decimal(0), _HOURLY, "hourly[4]")
    assert run.issue is not None
    assert run.issue.code == "contractual_fund_hours_unknown"


def test_a_partial_month_or_a_part_time_without_a_rule_is_a_limitation() -> None:
    """The whole amount, the open limitation of the CCNL traversed."""
    path = frozenset({f"ccnl/{PARTIAL_VARIANT}"})
    assert contractual_run(_ctx(_spec(), partial=True)).paths == path
    assert contractual_run(_ctx(_spec(), weekly=20)).paths == path
    whole = _spec(whole_in_partial_month=True)
    assert contractual_run(_ctx(whole, partial=True)).paths == frozenset()
    assert contractual_run(_ctx(_spec(), weekly=40)).paths == frozenset()


def test_proportional_clause_without_a_full_time_reference() -> None:
    """Without a full-time week there is no divisor; the €12 is unchanged."""
    ctx = _ctx(_spec(part_time_proportional=True), weekly=20, full=None)
    assert contractual_run(ctx).amount == Decimal(12)


@pytest.mark.parametrize("hourly", [False, True])
def test_new_hire_in_the_fourth_month(
    hourly: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Four €12 months plus six ratei give €54; hourly catch-up needs earlier hours."""
    deferral = ContributionDeferral(
        hired_from=date(2025, 12, 1), months=3, month_minimum_days=15, provenance=_OWNER
    )
    spec = _spec(
        deferral=deferral,
        hourly_categories=frozenset({WorkerCategory.OPERAIO}),
        extra_months=True,
    )
    category = WorkerCategory.OPERAIO if hourly else WorkerCategory.IMPIEGATO
    ctx = _ctx(spec, category=category, hours=Decimal(101), hired=date(2025, 12, 17))
    monkeypatch.setattr(contractual, "deferred_ratei", lambda _: 6)

    run = contractual_run(ctx)
    if hourly:
        assert run == ContractualRun(
            series=_HOURLY, issue=EARLIER_HOURS_UNKNOWN, key="hourly[4]"
        )
        extra = _ctx(
            spec, category=category, hours=Decimal(101), kind=RunKind.THIRTEENTH
        )
        assert contractual_run(extra) == ContractualRun()
    else:
        assert run == ContractualRun(
            Decimal(54), _MONTHLY, key="4", not_enrolled=_NOT_ENROLLED
        )


@pytest.mark.parametrize("hourly", [False, True])
def test_rate_not_yet_in_force_names_the_fund_and_agreement(hourly: bool) -> None:
    """On March 1, an otherwise applicable clause starting March 2 has a gap."""
    future = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 3, 2), valid_until=None, value=Decimal(10)
            ),
        )
    )
    spec = _spec(
        hourly_categories=frozenset({WorkerCategory.OPERAIO}),
        hourly_by_level={"4": future},
        monthly_by_level={"4": future},
    )
    category = WorkerCategory.OPERAIO if hourly else WorkerCategory.IMPIEGATO
    with pytest.raises(MissingRuleError) as error:
        contractual_run(_ctx(spec, category=category, hours=Decimal(100)))
    assert (error.value.ruleset, error.value.feature, error.value.as_of) == (
        "ccnl",
        FEATURE,
        date(2026, 3, 1),
    )


def test_contractual_rules_name_apprentice_and_supplement_sources() -> None:
    """The new apprentice amount takes its March source; the supplement inherits."""
    apprentice = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1),
                valid_until=date(2026, 3, 1),
                value=Decimal(7),
            ),
            ValidityPeriod(
                valid_from=date(2026, 3, 1),
                valid_until=None,
                value=Decimal(8),
                provenance=_OVERRIDE,
            ),
        )
    )
    supplement = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(2)
            ),
        )
    )
    ctx = _ctx(
        _spec(apprentice_monthly=apprentice, not_enrolled_monthly=supplement),
        contract=Apprentice(12),
    )
    assert contractual_rules(ctx, "agreement") == (
        ("agreement:contractual_fund_contribution[apprentice][2026-03-01]", _OVERRIDE),
        ("agreement:contractual_fund_contribution[not_enrolled][2026-01-01]", _OWNER),
    )


def test_a_new_hire_catches_up_the_hours_of_the_earlier_months() -> None:
    """Each month at 0.50 an hour, to the euro: 51 + 40 + 45 + 50 = 186."""
    deferral = ContributionDeferral(
        hired_from=date(2025, 12, 1), months=3, month_minimum_days=15, provenance=_OWNER
    )
    spec = _spec(
        deferral=deferral, hourly_categories=frozenset({WorkerCategory.OPERAIO})
    )
    ctx = _ctx(
        spec,
        category=WorkerCategory.OPERAIO,
        hours=Decimal(101),
        hired=date(2025, 12, 17),
    )
    earlier = (Decimal(80), Decimal(90), Decimal(100))
    cast("SimpleNamespace", ctx).request.earlier_ordinary_hours = earlier

    assert contractual_run(ctx) == ContractualRun(
        Decimal(186), _HOURLY, key="hourly[4]"
    )
