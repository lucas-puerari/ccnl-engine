"""The complete hourly percentage amounts and their clause decisions."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.hourly.services import (
    PercentageAmount,
    percentage_decisions,
    percentage_rules,
    percentage_settlement,
    run_percentages,
    upcoming_percentages,
)
from italian_payroll_engine.compensation.proration.duties.models import LevelPay
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.inputs import FixedTerm, Permanent
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import ShiftWorkEvent
from italian_payroll_engine.pay_item.policies import (
    ContributionAxis,
    PolicyContext,
    PolicyResolver,
    TaxAxis,
    TfrAxis,
)
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.working_time.types import ShiftKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.withholding.schedule.models import WithholdingSlot

_DAY = date(2026, 1, 1)
_BASE = Decimal("1579.49")


def _context(
    *,
    hours: str = "173",
    roles: frozenset[str] = frozenset(),
    ccnl: CCNL | None = None,
    day: date = _DAY,
    contract_type: object = Permanent(),
) -> RunContext:
    """Use the Art. 24(3) base for an ANCE hourly worker in January 2026.

    Returns:
        A run context with stated hours and the requested roles.
    """
    ccnl = ccnl or load_ccnl("edilizia-ance")
    chain = MonthlyPayChain(_BASE, Decimal(0), ())
    paid = Decimal(hours)
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=ccnl, tctx=SimpleNamespace(competence=day)),
            chain=chain,
            full_time_chain=chain,
            request=SimpleNamespace(
                events=(), contract_type=contract_type, roles=roles
            ),
            proration=SimpleNamespace(
                hourly=SimpleNamespace(
                    hours=paid,
                    holiday_hours=Decimal(0),
                    levels=(),
                    level_hours=Decimal(0),
                )
            ),
        ),
    )


def test_ance_entire_percentage_amounts_and_decisions() -> None:
    """Art. 5 B and Art. 18 pay on the Art. 24(3) base.

    1579.49 x 4.95% = 78.18; 1579.49 x 18.5% = 292.21,
    with 14.2% = 224.29 withheld.
    Art. 21 B is reserved for the railway role. The contract identity
    and named elements belong to each decision, not just its gross.
    """
    ctx = _context()
    spec = ctx.contract.ccnl.parameters.hourly_pay
    assert spec is not None
    riposi, cassa, _rail = spec.percentages
    assert run_percentages(ctx) == (
        PercentageAmount(riposi, _BASE, Decimal("0.0495"), Decimal("78.18")),
        PercentageAmount(
            cassa,
            _BASE,
            Decimal("0.185"),
            Decimal("292.21"),
            Decimal("0.142"),
            Decimal("224.29"),
        ),
    )
    expected_allowances = "CONTINGENZA,CAPOSQUADRA,CAPOSQUADRA_ARMAMENTO_PIU_GRUPPI"
    decisions = percentage_decisions(ctx)
    assert len(decisions) == 2
    for decision, code, reason, rate, amount, extra in (
        (decisions[0], "RIPOSI_ANNUI", "hourly_percentage_paid", "0.0495", "78.18", {}),
        (
            decisions[1],
            "CASSA_EDILE",
            "cassa_edile_accrued",
            "0.185",
            "292.21",
            {"net_rate": Decimal("0.142"), "accrual": Decimal("224.29")},
        ),
    ):
        assert decision.capability == "base_salary"
        assert decision.status.value == "final"
        assert decision.reason_code == reason
        assert decision.rule == f"ccnl/edilizia-ance:hourly_pay.percentages[{code}]"
        assert decision.rule_version == "2026.2"
        assert decision.amount == Decimal(amount)
        assert decision.inputs == {
            "settlement": "cash" if code == "RIPOSI_ANNUI" else "cassa_edile",
            "base": _BASE,
            "rate": Decimal(rate),
            "base_allowances": expected_allowances,
            **extra,
        }
        assert (
            decision.source
            == (riposi if code == "RIPOSI_ANNUI" else cassa).provenance.location
        )
    assert percentage_rules(ctx) == (
        ("ccnl/edilizia-ance:hourly_pay.percentages[RIPOSI_ANNUI]", riposi.provenance),
        ("ccnl/edilizia-ance:hourly_pay.percentages[CASSA_EDILE]", cassa.provenance),
    )


@pytest.mark.parametrize("shift", [0, 36])
def test_cooperative_rest_pay_records_the_absorbed_hours(shift: int) -> None:
    """Art. 47: 36 shift hours absorb 88/52 hours of the level 3 rest pay."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        ccnl_id="edilizia-cooperative-ancpl",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        roles=frozenset({"turni_sei_per_sei"}),
        ordinary_hours_worked=ContributableHours(Decimal(160)),
        events=(
            ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(shift), kind=ShiftKind.DAY),
        )
        if shift
        else (),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    (rest,) = (
        d for d in percentage_decisions(ctx) if d.rule.endswith("[RIPOSI_ANNUI]")
    )

    hourly = (Decimal("1445.31") + Decimal("519.54")) / 173
    cents = Decimal("0.01")
    before = (160 * hourly * Decimal("0.0495")).quantize(cents)
    reduction = (hourly * 88 / 52 * shift / 36).quantize(cents)
    assert rest.amount == before - reduction
    if shift:
        assert rest.inputs["absorbed"] == reduction
    else:
        assert "absorbed" not in rest.inputs


def test_railway_percentage_is_only_due_for_railway_work() -> None:
    """Art. 21 B: 15% of the Art. 24(3) base, 1579.49 x 15% = 236.92.

    An ordinary worker earns only Art. 5 B and Art. 18; the railway role
    earns the additional amount for actual work, not for other workers.
    """
    ctx = _context(roles=frozenset({"armamento_ferroviario"}))
    (rail,) = [
        a for a in run_percentages(ctx) if a.percentage.code == "CANTIERE_FERROVIARIO"
    ]
    assert rail == PercentageAmount(
        rail.percentage, _BASE, Decimal("0.15"), Decimal("236.92")
    )
    assert len(percentage_decisions(ctx)) == 3


def test_upcoming_regular_months_count_only_due_percentages() -> None:
    """Art. 5 B, Art. 18 and Art. 21 B contribute to the projection.

    Monthly shares are 78.18, 292.21 and, for railway workers alone, 236.92.
    Two regular payments project 740.78 or 1214.62; none project zero.
    A contract without hourly percentages projects monetary zero.
    """
    ctx = _context()
    regular = cast(
        "WithholdingSlot",
        SimpleNamespace(run=SimpleNamespace(run_kind=RunKind.REGULAR)),
    )
    other = cast(
        "WithholdingSlot",
        SimpleNamespace(run=SimpleNamespace(run_kind=RunKind.THIRTEENTH)),
    )
    one_euro = MonthlyPayChain(Decimal(1), Decimal(0), ())
    for chain, roles, expected in (
        (ctx.chain, frozenset(), "740.78"),
        (ctx.chain, frozenset({"armamento_ferroviario"}), "1214.62"),
        # 0.0495 and 0.185 round to 0.05 and 0.19 per slot.
        (one_euro, frozenset(), "0.48"),
    ):
        assert upcoming_percentages(
            ctx.contract.ccnl,
            chain,
            _DAY,
            (regular, other, regular),
            Permanent(),
            roles,
        ) == Decimal(expected)
    assert (
        upcoming_percentages(
            ctx.contract.ccnl, ctx.chain, _DAY, (other,), Permanent(), frozenset()
        )
        == 0
    )
    no_percentages = ctx.contract.ccnl.model_copy(
        update={
            "parameters": ctx.contract.ccnl.parameters.model_copy(
                update={"hourly_pay": None}
            )
        }
    )
    empty = upcoming_percentages(
        no_percentages, ctx.chain, _DAY, (regular,), Permanent(), frozenset()
    )
    assert empty == Decimal(0)
    assert isinstance(empty, Decimal)


def test_railway_gate_does_not_skip_the_ordinary_percentages() -> None:
    """Art. 21 B is role-only; Art. 5 B and Art. 18 still pay 370.39.

    Clause ordering cannot make a railway-only 15% suppress the ordinary
    4.95% and 18.5% for a worker without the railway assignment.
    """
    ccnl = load_ccnl("edilizia-ance")
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    riposi, cassa, rail = spec.percentages
    reordered = spec.model_copy(update={"percentages": (rail, riposi, cassa)})
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(update={"hourly_pay": reordered})
        }
    )
    assert tuple(a.amount for a in run_percentages(_context(ccnl=ccnl))) == (
        Decimal("78.18"),
        Decimal("292.21"),
    )


def test_art_54_bis_projects_only_the_qualified_fixed_term_share() -> None:
    """Operai agricoli Art. 50 and Art. 54-bis, from 1 January 2027.

    On 1000 of contractual pay the 30.44% terzo elemento is 304.40;
    three qualifying years add 0.4%, or 4.00, in each regular slot.
    A permanent worker or two-year fixed term receives only 304.40.
    """
    ccnl = load_ccnl("operai-agricoli-florovivaisti")
    fixed = ccnl.parameters.fixed_term_pay
    assert fixed is not None
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"hourly_pay": fixed.hourly_pay}
            )
        }
    )
    chain = MonthlyPayChain(Decimal(1000), Decimal(0), ())
    slot = cast(
        "WithholdingSlot",
        SimpleNamespace(run=SimpleNamespace(run_kind=RunKind.REGULAR)),
    )
    for contract, expected in (
        (Permanent(), "304.40"),
        (FixedTerm(qualifying_years=2), "304.40"),
        (FixedTerm(qualifying_years=3), "308.40"),
    ):
        assert upcoming_percentages(
            ccnl, chain, date(2027, 1, 1), (slot,), contract, frozenset()
        ) == Decimal(expected)


def test_missing_net_rate_identifies_the_clause_and_the_date() -> None:
    """Art. 18 and Allegato D require the 14.2% net accrual on 1 January 2026.

    A missing net schedule cannot turn 292.21 gross into cash without
    identifying the salary rule and the applicable agreement.
    """
    ccnl = load_ccnl("edilizia-ance")
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    riposi, cassa, rail = spec.percentages
    late = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2027, 1, 1), valid_until=None, value=Decimal("0.142")
            ),
        )
    )
    cassa = cassa.model_copy(update={"net_rate": late})
    spec = spec.model_copy(update={"percentages": (riposi, cassa, rail)})
    ccnl = ccnl.model_copy(
        update={"parameters": ccnl.parameters.model_copy(update={"hourly_pay": spec})}
    )
    with pytest.raises(MissingRuleError) as raised:
        run_percentages(_context(ccnl=ccnl))
    assert raised.value.as_of == _DAY
    assert raised.value.feature == "base_salary"
    assert raised.value.ruleset == "edilizia-ance"


def test_2027_unversioned_clauses_name_the_competence_year() -> None:
    """Art. 5 B: 1579.49 x 4.95% = 78.18 on 1 January 2027.

    Without a ruleset, the applicable year's agreement identifies the
    payment and its provenance, rather than a missing year.
    """
    ccnl = load_ccnl("edilizia-ance").model_copy(update={"ruleset": None})
    ctx = _context(ccnl=ccnl, day=date(2027, 1, 1))
    riposi = percentage_decisions(ctx)[0]
    assert riposi.amount == Decimal("78.18")
    assert riposi.rule_version == "2027"
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    assert percentage_rules(ctx)[0] == (
        "ccnl/edilizia-ance:hourly_pay.percentages[RIPOSI_ANNUI]",
        spec.percentages[0].provenance,
    )


def test_paid_holidays_do_not_reduce_the_percentage_base() -> None:
    """Art. 5 B and Art. 18: 133 worked plus 40 paid holiday hours.

    On 1579.49 of paid monthly elements, riposi is 78.18 and Cassa
    is 292.21 gross, not the percentage of 93 worked hours.
    """
    ctx = _context(hours="133")
    cast("SimpleNamespace", ctx.proration.hourly).holiday_hours = Decimal(40)
    amounts = run_percentages(ctx)
    assert tuple((a.base, a.rate, a.amount) for a in amounts) == (
        (_BASE, Decimal("0.0495"), Decimal("78.18")),
        (_BASE, Decimal("0.185"), Decimal("292.21")),
    )


def test_agricultural_percentage_without_named_allowances() -> None:
    """Operai agricoli Art. 50: 30.44% of 1000 = 304.40.

    Before three qualifying years Art. 54-bis contributes zero; no
    allowance is named in the terzo elemento's base.
    """
    ccnl = load_ccnl("operai-agricoli-florovivaisti")
    fixed = ccnl.parameters.fixed_term_pay
    assert fixed is not None
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"hourly_pay": fixed.hourly_pay}
            )
        }
    )
    ctx = _context(
        ccnl=ccnl, day=date(2027, 1, 1), contract_type=FixedTerm(qualifying_years=2)
    )
    cast("SimpleNamespace", ctx).chain = MonthlyPayChain(Decimal(1000), Decimal(0), ())
    decisions = percentage_decisions(ctx)
    assert len(decisions) == 1
    decision = decisions[0]
    assert decision.capability == "base_salary"
    assert decision.status.value == "final"
    assert decision.reason_code == "hourly_percentage_paid"
    assert (
        decision.rule
        == "ccnl/operai-agricoli-florovivaisti:hourly_pay.percentages[TERZO_ELEMENTO]"
    )
    assert ccnl.ruleset is not None
    assert decision.rule_version == ccnl.ruleset.version
    assert decision.amount == Decimal("304.40")
    assert decision.inputs == {
        "settlement": "cash",
        "base": Decimal(1000),
        "rate": Decimal("0.3044"),
        "base_allowances": "none",
    }
    assert decision.source == fixed.hourly_pay.percentages[0].provenance.location
    cast("SimpleNamespace", ctx.contract.tctx).payment = date(2027, 1, 1)
    runtime = cast(
        "RunContext",
        SimpleNamespace(
            **vars(ctx),
            resolver=bundled_policies(),
            policy_context=PolicyContext(
                2027, date(2027, 1, 1), ccnl_id="operai-agricoli-florovivaisti"
            ),
            cp=CompetencePeriod(year=2027, month=1),
            run_id="regular",
        ),
    )
    settlement = percentage_settlement(runtime)
    assert tuple(item.amount for item in settlement.items) == (Decimal("304.40"),)
    assert tuple(entry.amount for entry in settlement.entries) == (Decimal("304.40"),)
    assert (settlement.inps_base, settlement.tfr_base, settlement.irpef_base) == (
        Decimal("304.40"),
        Decimal(0),
        Decimal("304.40"),
    )
    assert isinstance(settlement.tfr_base, Decimal)
    assert settlement.issues == ()
    assert settlement.renewal_taxed == 0
    assert settlement.renewal is None


def test_overtime_scales_the_paid_hours_including_holidays() -> None:
    """Operai agricoli Art. 44 and Art. 50: 10 extra on 100 paid hours.

    Of the 100 paid hours, 20 are holidays; the 30.44% terzo elemento
    of 1000 grows from 304.40 to 334.84 (110 / 100), not 380.50.
    """
    ccnl = load_ccnl("operai-agricoli-florovivaisti")
    fixed = ccnl.parameters.fixed_term_pay
    assert fixed is not None
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"hourly_pay": fixed.hourly_pay}
            )
        }
    )
    ctx = _context(
        ccnl=ccnl,
        day=date(2027, 1, 1),
        hours="80",
        contract_type=FixedTerm(qualifying_years=2),
    )
    cast("SimpleNamespace", ctx.proration.hourly).holiday_hours = Decimal(20)
    cast("SimpleNamespace", ctx.request).events = (
        OvertimeEvent(date(2027, 1, 1), Decimal(10)),
    )
    cast("SimpleNamespace", ctx).chain = MonthlyPayChain(Decimal(1000), Decimal(0), ())
    assert tuple((a.base, a.rate, a.amount) for a in run_percentages(ctx)) == (
        (Decimal(1100), Decimal("0.3044"), Decimal("334.84")),
    )


def test_railway_level_hours_include_dated_hourly_elements() -> None:
    """Art. 21 B: 15% on 173 worked hours, 10 at the higher level.

    On 1579.49 / 173 per hour, plus a named 1.00 hourly element on
    10 higher-level hours, the base is 1589.49 and 15% is 238.42.
    """
    ctx = _context(roles=frozenset({"armamento_ferroviario"}))
    allowance = Allowance(
        code="CONTINGENZA",
        description="Hourly named element",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal(0)),
            )
        ),
        hourly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal(1)),
            )
        ),
    )
    level = LevelPay(
        level_code="2",
        hours=Decimal(10),
        divisor=Decimal(173),
        chain=MonthlyPayChain(_BASE, Decimal(0), ((allowance, Decimal(0)),)),
    )
    cast("SimpleNamespace", ctx.proration.hourly).levels = (level,)
    cast("SimpleNamespace", ctx.proration.hourly).level_hours = Decimal(10)
    rail = run_percentages(ctx)[-1]
    assert rail.percentage.code == "CANTIERE_FERROVIARIO"
    assert (
        rail.base,
        rail.rate,
        rail.amount,
        rail.net_rate,
        rail.accrual,
        rail.absorbed,
    ) == (
        Decimal("1589.49"),
        Decimal("0.15"),
        Decimal("238.42"),
        None,
        Decimal(0),
        Decimal(0),
    )


def test_settlement_posts_gross_and_accrual_to_distinct_bases() -> None:
    """Art. 5 B, Art. 18 and Art. 33: 78.18 + 292.21 = 370.39.

    Both gross earnings enter INPS, TFR and IRPEF; only the 14.2%
    Cassa accrual (224.29) is withheld, not deducted from these bases.
    """
    ctx = _context()
    cast("SimpleNamespace", ctx.contract.tctx).payment = _DAY
    policy_context = PolicyContext(2026, _DAY, ccnl_id="edilizia-ance")
    runtime = cast(
        "RunContext",
        SimpleNamespace(
            **vars(ctx),
            resolver=bundled_policies(),
            policy_context=policy_context,
            cp=CompetencePeriod(year=2026, month=1),
            run_id="regular",
        ),
    )
    result = percentage_settlement(runtime)
    assert tuple(item.amount for item in result.items) == (
        Decimal("78.18"),
        Decimal("292.21"),
        Decimal("224.29"),
    )
    assert tuple(entry.amount for entry in result.entries) == (
        Decimal("78.18"),
        Decimal("292.21"),
        Decimal("224.29"),
    )
    assert (result.inps_base, result.tfr_base, result.irpef_base) == (
        Decimal("370.39"),
        Decimal("370.39"),
        Decimal("370.39"),
    )
    assert result.issues == ()
    assert result.renewal_taxed == 0
    assert result.renewal is None


@pytest.mark.parametrize("axis", ["contribution", "tfr", "tax"])
def test_excluded_policy_axis_does_not_add_percentage_to_its_base(axis: str) -> None:
    """Art. 5 B and Art. 18: 78.18 + 292.21 = 370.39 gross.

    A policy explicitly excluding one base cannot add 370.39 there;
    the other two bases still receive the full gross.
    """
    ctx = _context()
    cast("SimpleNamespace", ctx.contract.tctx).payment = _DAY
    policy_context = PolicyContext(2026, _DAY, ccnl_id="edilizia-ance")
    resolver = bundled_policies()
    original = resolver.resolve("hourly_percentage_earning", policy_context)
    assert original is not None
    if axis == "contribution":
        excluded = replace(original, contribution=ContributionAxis.EXCLUDED)
    elif axis == "tfr":
        excluded = replace(original, tfr=TfrAxis.EXCLUDED)
    else:
        excluded = replace(original, tax=TaxAxis.EXEMPT)
    proxy = cast(
        "PolicyResolver",
        SimpleNamespace(
            resolve=lambda kind, context: (
                excluded
                if kind == "hourly_percentage_earning"
                else resolver.resolve(kind, context)
            )
        ),
    )
    runtime = cast(
        "RunContext",
        SimpleNamespace(
            **vars(ctx),
            resolver=proxy,
            policy_context=policy_context,
            cp=CompetencePeriod(year=2026, month=1),
            run_id="regular",
        ),
    )
    result = percentage_settlement(runtime)
    expected = tuple(
        Decimal(0) if name == axis else Decimal("370.39")
        for name in ("contribution", "tfr", "tax")
    )
    assert (result.inps_base, result.tfr_base, result.irpef_base) == expected
    assert tuple(item.amount for item in result.items) == (
        Decimal("78.18"),
        Decimal("292.21"),
        Decimal("224.29"),
    )
    assert tuple(entry.amount for entry in result.entries) == (
        Decimal("78.18"),
        Decimal("292.21"),
        Decimal("224.29"),
    )
    assert result.issues == ()
    assert result.renewal_taxed == 0
    assert result.renewal is None
