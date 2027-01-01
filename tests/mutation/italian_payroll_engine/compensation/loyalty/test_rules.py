"""Construction Art. 65: a monthly award at each qualifying hire anniversary.

With EUR 2,000 monthly chain pay and one award month, the award is EUR 2,000;
INPS, TFR and IRPEF bases each increase by EUR 2,000, not extra-month pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.loyalty.models import LoyaltyPremium
from italian_payroll_engine.compensation.loyalty.rules import (
    _award_anniversary,
    _qualified_before,
    loyalty_premium,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult


def _context(
    month: int = 4,
    start: date | None = date(2006, 4, 15),
    *,
    kind: RunKind = RunKind.REGULAR,
    service_start: date | None = None,
    agreement: str = "edilizia-artigianato-cna",
    year: int = 2026,
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(
                    ruleset=None,
                    meta=SimpleNamespace(ccnl_id=agreement),
                    parameters=SimpleNamespace(
                        loyalty_premium=SimpleNamespace(
                            service_years=20,
                            months=Decimal(1),
                            recurrence="annual",
                            categories=(
                                WorkerCategory.IMPIEGATO,
                                WorkerCategory.QUADRO,
                            ),
                            subsectors=(),
                            in_service_on=None,
                            manual_monthly_pay=False,
                            levels=(),
                            service_basis="actual",
                            early_hours={},
                            dismissal_pro_rata=False,
                            manual_hours=None,
                            base_allowances=None,
                            provenance=SimpleNamespace(
                                location=SimpleNamespace(section="Art. 65")
                            ),
                        )
                    ),
                ),
                tctx=SimpleNamespace(payment=date(year, month, 27)),
            ),
            request=SimpleNamespace(
                employer=SimpleNamespace(subsector=None),
                employment_period=(
                    None
                    if start is None
                    else EmploymentPeriod(
                        started_on=start,
                        uninterrupted_service_started_on=service_start,
                    )
                ),
                period_id=SimpleNamespace(year=year, month=month),
            ),
            worker_category=WorkerCategory.IMPIEGATO,
            run_kind=kind,
            regular_chain=SimpleNamespace(
                base=Decimal(1800), seniority=Decimal(200), allowances=()
            ),
            resolver=bundled_policies(),
            policy_context=PolicyContext(year=year, as_of=date(year, month, 27)),
            run_id=f"{year}_{month:02d}_regular",
            cp=CompetencePeriod(year=year, month=month),
        ),
    )


def test_historical_in_service_gate_and_monthly_manual_award() -> None:
    """EUR 2,000 monthly pay times 3 = EUR 6,000 once, with no TFR base.

    A 1997 hire vests in 2022, not again in 2026; a 2001 hire cannot
    qualify for a 1997 in-service cohort even when 25 years pass in 2026.
    """

    def eligible(start: date, year: int) -> RunContext:
        ctx = cast("SimpleNamespace", _context(month=4, start=start, year=year))
        ctx.worker_category = WorkerCategory.OPERAIO
        ctx.contract.ccnl.parameters.loyalty_premium = SimpleNamespace(
            service_years=25,
            months=Decimal(3),
            recurrence="once",
            categories=(WorkerCategory.OPERAIO,),
            subsectors=(),
            manual_hours=None,
            base_allowances=None,
            manual_monthly_pay=True,
            in_service_on=date(1997, 12, 22),
            levels=(),
            service_basis="actual",
            early_hours={},
            dismissal_pro_rata=False,
            provenance=SimpleNamespace(location=SimpleNamespace(section="Art. 43")),
        )
        return cast("RunContext", ctx)

    cohort = eligible(date(1997, 4, 15), 2022)
    clause = cast("SimpleNamespace", cohort.contract.ccnl.parameters.loyalty_premium)
    clause.in_service_on = date(1997, 4, 15)
    paid = loyalty_premium(cohort)
    assert paid.amount == Decimal(6000)
    assert paid.items[0].kind == "bonus_earning"
    assert paid.taxed == (True, False, True)
    updated = paid.added_to(_EventTotals(*(Decimal(0),) * 7))
    assert (updated.inps_base, updated.tfr_base, updated.irpef_base) == (
        Decimal(6000),
        Decimal(0),
        Decimal(6000),
    )
    assert loyalty_premium(eligible(date(1997, 4, 15), 2026)).amount == 0
    assert loyalty_premium(eligible(date(2001, 4, 15), 2026)).amount == 0


def test_twentieth_anniversary_posts_earning_and_all_three_bases() -> None:
    """EUR 1,800 base + EUR 200 seniority = EUR 2,000 in each base."""
    ctx = _context()
    paid = loyalty_premium(ctx)
    assert paid.amount == Decimal(2000)
    assert paid.items[0].kind == "loyalty_premium_earning"
    assert paid.entries[0].amount == Decimal(2000)
    assert paid.entries[0].policy_decision_id is not None
    assert paid.taxed == (True, True, True)
    (decision,) = paid.decisions
    assert (decision.reason_code, decision.capability) == (
        "loyalty_anniversary",
        "base_salary",
    )
    assert decision.inputs == {"service_years": "20", "monthly": Decimal(2000)}
    assert decision.amount == Decimal(2000)
    assert decision.rule_version == "2026"
    clause = ctx.contract.ccnl.parameters.loyalty_premium
    assert clause is not None
    assert decision.source is clause.provenance.location
    totals = _EventTotals(
        inps_base=Decimal(0),
        tfr_base=Decimal(0),
        irpef_base=Decimal(0),
        fringe_value=Decimal(0),
        fringe_inps=Decimal(0),
        fringe_irpef=Decimal(0),
        substitute_base=Decimal(0),
    )
    updated = paid.added_to(totals)
    assert (updated.inps_base, updated.tfr_base, updated.irpef_base) == (
        Decimal(2000),
        Decimal(2000),
        Decimal(2000),
    )


@pytest.mark.parametrize(
    ("month", "start", "kind"),
    [
        (5, date(2006, 4, 15), RunKind.REGULAR),
        (4, date(2007, 4, 15), RunKind.REGULAR),
        (4, None, RunKind.REGULAR),
        (4, date(2006, 4, 15), RunKind.THIRTEENTH),
    ],
)
def test_no_award_outside_qualifying_regular_anniversary(
    month: int, start: date | None, kind: RunKind
) -> None:
    """EUR 2,000 chain pay produces EUR 0 absent a qualifying anniversary."""
    paid = loyalty_premium(_context(month, start, kind=kind))
    assert paid.amount == 0
    assert not paid.items
    assert not paid.entries


@pytest.mark.parametrize(
    "agreement", ["edilizia-artigianato-cna", "edilizia-pmi-confapi-aniem"]
)
def test_actual_uninterrupted_service_controls_award_month(agreement: str) -> None:
    """EUR 1,800 + EUR 200 = EUR 2,000 in April 2026 with no excluded service.

    With a 2007 actual-service start the same hire
    anniversary pays EUR 0 in 2026, and EUR 2,000 in April 2027.
    """
    without = _context(agreement=agreement)
    excluded = _context(service_start=date(2007, 4, 15), agreement=agreement)
    vested = _context(
        start=date(2005, 4, 15),
        service_start=date(2006, 4, 15),
        agreement=agreement,
    )
    assert loyalty_premium(without).amount == Decimal(2000)
    assert loyalty_premium(excluded).amount == Decimal(0)
    assert loyalty_premium(
        _context(service_start=date(2007, 4, 15), agreement=agreement, year=2027)
    ).amount == Decimal(2000)
    assert loyalty_premium(vested).amount == Decimal(2000)


def test_group_service_before_hire_preserves_hire_anniversary() -> None:
    """A 2010 hire with group service since 2006 gets EUR 2,000 in April.

    The April 2026 award is EUR 2,000, not EUR 0; March pays EUR 0.
    """
    april = _context(
        start=date(2010, 4, 15),
        service_start=date(2006, 4, 15),
        agreement="edilizia-pmi-confapi-aniem",
    )
    march = _context(
        3,
        start=date(2010, 4, 15),
        service_start=date(2006, 4, 15),
        agreement="edilizia-pmi-confapi-aniem",
    )
    assert loyalty_premium(april).amount == Decimal(2000)
    assert loyalty_premium(march).amount == 0


def test_service_start_after_hire_anniversary_waits_for_next_year() -> None:
    """Twenty years complete on April 30: April 15 pays EUR 0, not EUR 2,000."""
    assert loyalty_premium(_context(service_start=date(2006, 4, 30))).amount == 0


def test_actual_service_cannot_start_after_employment_ends() -> None:
    """An impossible service start is rejected rather than paying EUR 2,000."""
    with pytest.raises(InvalidInputError, match="uninterrupted service cannot start"):
        EmploymentPeriod(
            started_on=date(2006, 4, 15),
            ended_on=date(2026, 4, 14),
            uninterrupted_service_started_on=date(2026, 4, 15),
        )


def test_later_anniversary_still_pays() -> None:
    """At 21 completed years, the EUR 2,000 award recurs."""
    assert loyalty_premium(_context(start=date(2005, 4, 15))).amount == 2000


@pytest.mark.parametrize(
    ("category", "subsector", "start", "expected"),
    [
        (WorkerCategory.IMPIEGATO, "saccarifero", date(2001, 4, 15), Decimal(2000)),
        (
            WorkerCategory.OPERAIO,
            "saccarifero",
            date(2001, 4, 15),
            Decimal("2312.14"),
        ),
        (WorkerCategory.IMPIEGATO, "carni", date(2001, 4, 15), Decimal(0)),
        (WorkerCategory.IMPIEGATO, "saccarifero", date(2002, 4, 15), Decimal(0)),
        (WorkerCategory.IMPIEGATO, "saccarifero", date(2000, 4, 15), Decimal(0)),
    ],
)
def test_one_time_subsector_award(
    category: WorkerCategory, subsector: str, start: date, expected: Decimal
) -> None:
    """EUR 2,000 monthly pays EUR 2,000 or 200 times (2,000 / 173) = 2,312.14.

    Non-sugar branches, year 24 and year 26 pay zero. The policy includes
    the award in contribution and income-tax bases, but Art. 73 excludes
    it from the enumerated TFR pay elements.
    """
    ctx = cast("SimpleNamespace", _context(start=start))
    ctx.contract.ccnl.parameters.loyalty_premium = SimpleNamespace(
        service_years=25,
        months=Decimal(1),
        recurrence="once",
        categories=(WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO),
        subsectors=("saccarifero",),
        in_service_on=None,
        manual_monthly_pay=False,
        levels=(),
        service_basis="actual",
        early_hours={},
        dismissal_pro_rata=False,
        manual_hours=Decimal(200),
        base_allowances=None,
        hourly_divisor=None,
        provenance=SimpleNamespace(location=SimpleNamespace(section="Rule 25")),
    )
    ctx.contract.ccnl.parameters.hourly_divisor = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1),
                valid_until=date(2026, 4, 16),
                value=Decimal(173),
            ),
            ValidityPeriod(
                valid_from=date(2026, 4, 16), valid_until=None, value=Decimal(200)
            ),
        )
    )
    ctx.request.employer = SimpleNamespace(subsector=subsector)
    ctx.worker_category = category
    paid = loyalty_premium(cast("RunContext", ctx))
    assert paid.amount == expected
    assert paid.taxed == ((True, False, True) if expected else (False, False, False))
    if expected:
        assert paid.items[0].kind == "bonus_earning"


def test_manual_milestone_requires_hourly_wages() -> None:
    """A manual award cannot silently pay EUR 2,000 instead of 200 hourly wages."""
    with pytest.raises(ValueError, match="manual_hours is required"):
        LoyaltyPremium.model_validate({
            "service_years": 25,
            "recurrence": "once",
            "categories": ["operaio"],
            "provenance": {"status": "missing"},
        })


def test_manual_monthly_wages_cannot_also_specify_hourly_wages() -> None:
    """EUR 2,000 monthly cannot also mean 200 times EUR 2,000 / 173."""
    with pytest.raises(ValueError, match="cannot be combined"):
        LoyaltyPremium.model_validate({
            "service_years": 25,
            "recurrence": "once",
            "categories": ["operaio"],
            "manual_hours": "200",
            "manual_monthly_pay": True,
            "provenance": {"status": "missing"},
        })


@pytest.mark.parametrize("divisor", [None, SimpleNamespace(value=None)])
def test_manual_milestone_without_hourly_divisor_pays_nothing(
    divisor: SimpleNamespace | None,
) -> None:
    """Without a known hourly wage EUR 2,000 cannot imply an award amount."""
    ctx = cast("SimpleNamespace", _context(start=date(2001, 4, 15)))
    ctx.contract.ccnl.parameters.loyalty_premium = SimpleNamespace(
        service_years=25,
        months=Decimal(1),
        recurrence="once",
        categories=(WorkerCategory.OPERAIO,),
        subsectors=(),
        in_service_on=None,
        manual_monthly_pay=False,
        levels=(),
        service_basis="actual",
        early_hours={},
        dismissal_pro_rata=False,
        manual_hours=Decimal(200),
        base_allowances=None,
        hourly_divisor=None,
    )
    ctx.contract.ccnl.parameters.hourly_divisor = SimpleNamespace(
        period_at=lambda _day: divisor
    )
    ctx.worker_category = WorkerCategory.OPERAIO
    assert loyalty_premium(cast("RunContext", ctx)).amount == 0


@pytest.mark.parametrize(
    ("month", "snapshot", "end", "expected"),
    [
        (3, date(2026, 2, 28), date(2026, 3, 28), date(2026, 4, 15)),
        (4, date(2026, 3, 1), date(2026, 4, 1), date(2026, 4, 15)),
        (4, date(2026, 3, 1), date(2026, 3, 31), None),
    ],
)
def test_recognised_service_accepts_the_prior_day_snapshot_and_first_day_exit(
    month: int, snapshot: date, end: date, expected: date | None
) -> None:
    """239 months become 240 on 28 March or 1 April, before or at exit."""
    ctx = cast("SimpleNamespace", _context(month, date(2008, 4, 15)))
    ctx.request.seniority = SeniorityFact(239, snapshot, SenioritySource.PAYSLIP)
    clause = LoyaltyPremium.model_validate({
        "service_years": 20,
        "recurrence": "once",
        "service_basis": "recognised",
        "categories": ["impiegato"],
        "provenance": {"status": "missing"},
    })
    period = EmploymentPeriod(date(2008, 4, 15), end)
    assert _award_anniversary(cast("RunContext", ctx), clause, period) == expected


def test_a_leap_day_hire_qualifies_on_february_28() -> None:
    """Twenty years from February 29, 2080 end on February 28, 2100."""
    ctx = _context(2, date(2080, 2, 29), year=2100)
    clause = ctx.contract.ccnl.parameters.loyalty_premium
    assert clause is not None
    period = EmploymentPeriod(date(2080, 2, 29), date(2100, 2, 28))
    assert _award_anniversary(ctx, clause, period) == date(2100, 2, 28)
    assert _qualified_before(date(2028, 2, 29), date(2027, 2, 28))


@pytest.mark.census("edilizia-artigianato-cna")
def test_cna_agreement_anniversary_is_posted_only_for_clerical_worker() -> None:
    """A 20-year hire anniversary pays one run-chain monthly award, not zero."""

    def run(month: int) -> PeriodResult:
        return calculate_period(
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(20)),
                period_id=PeriodId(2026, month),
                payment_date=date(2026, month, 27),
                ccnl_id="edilizia-artigianato-cna",
                level_code="7",
                opening_state=PeriodState.zero(),
                roles=frozenset(),
                events=(),
                employment_period=EmploymentPeriod(started_on=date(2006, 4, 15)),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

    april = run(4)
    may = run(5)
    award = [i for i in april.pay_items if i.kind == "loyalty_premium_earning"]
    assert len(award) == 1
    assert award[0].amount > 0
    assert not [i for i in may.pay_items if i.kind == "loyalty_premium_earning"]


def test_ance_impiegato_twentieth_anniversary_amount_and_timing() -> None:
    """The 20-year award is EUR 2,143.99; the preceding month pays zero.

    EUR 1,564.31 minimum + 521.25 cost-of-living + 10.33 EDR
    + 5 x 9.62 seniority increments = EUR 2,143.99.
    This is the run-chain approximation of Art. 44 items 1-15; the provincial
    and individual elements are absent. The preceding month pays EUR 0.
    """

    def run(month: int) -> PeriodResult:
        return calculate_period(
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(20)),
                period_id=PeriodId(2026, month),
                payment_date=date(2026, month, 27),
                ccnl_id="edilizia-ance-impiegati",
                level_code="4",
                opening_state=PeriodState.zero(),
                roles=frozenset(),
                events=(),
                employment_period=EmploymentPeriod(started_on=date(2006, 4, 15)),
                seniority=SeniorityFact(239, date(2026, 3, 1), SenioritySource.PAYSLIP),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

    april = run(4)
    march = run(3)
    award = [i for i in april.pay_items if i.kind == "loyalty_premium_earning"]
    assert len(award) == 1
    assert award[0].amount == Decimal("2143.99")
    assert not [i for i in march.pay_items if i.kind == "loyalty_premium_earning"]


@pytest.mark.parametrize(("level", "amount"), [("3", Decimal(2000)), ("4", Decimal(0))])
def test_the_award_of_a_clause_by_level(level: str, amount: Decimal) -> None:
    """A clause that lists level 3 pays 1,800 + 200 to it and nothing to 4."""
    ctx = cast("SimpleNamespace", _context())
    ctx.contract.ccnl.parameters.loyalty_premium.levels = ("3",)
    ctx.request.level_code = level

    assert loyalty_premium(cast("RunContext", ctx)).amount == amount
