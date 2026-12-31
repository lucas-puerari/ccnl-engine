"""Nurses' overtime eligibility, contribution allocation and withholding."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.balance.persistence.migration.services import (
    STATE_MIGRATIONS,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.handlers import (
    EventEffect,
    FringeThreshold,
    _EventHandlerCtx,
)
from italian_payroll_engine.event.total.handlers import _EventAccumulator
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import EmploymentSector, Permanent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.regime.eligibility.rules import assess_regime
from italian_payroll_engine.regime.handlers import (
    _nurse_outcome,
    _paid_overtime,
    _post_tax,
)
from italian_payroll_engine.regime.nurse.rules import (
    NurseOvertimeBasis,
    nurse_contribution_rate,
    nurse_regime,
)
from italian_payroll_engine.regime.requirement.rules import RegimeFacts
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.working_time.types import OvertimeKind
from tests.integration.italian_payroll_engine.default.builders import _january
from tests.knowledge.italian_payroll_engine.period.builders import CONCIA_D2

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.regime.nurse.rules import NurseOvertimeCoverage

D = Decimal
_DAY = date(2026, 3, 10)
_EXTRA = OvertimeEvent(_DAY, D(10))
_PUBLIC = Employment(
    "sanita-aran", "PROFESSIONISTI", Permanent(), roles=frozenset({"infermiere"})
)
_PRIVATE = Employment("sanita-privata-aiop-aris", "D", Permanent())
_REQUEST = PeriodInput(
    run=PayrollRun.regular(2026, 3),
    payment_date=date(2026, 3, 28),
    employment=_PUBLIC,
    employer=EmployerProfile(headcount=Headcount(50)),
)


def _decisions(result: PeriodResult) -> list[CalculationDecision]:
    return [
        d for d in result.decisions if d.capability == "nurse_overtime_substitute_tax"
    ]


def test_ssn_net_overtime_and_f24() -> None:
    """The total rounds once to 7.53, including when hours are split."""
    engine = PayrollEngine.bundled()
    base = engine.calculate_period(_REQUEST)
    ordinary = engine.calculate_period(
        replace(
            _REQUEST,
            employment=replace(_PUBLIC, sector=EmploymentSector.PRIVATE),
            facts=PeriodFacts(events=(_EXTRA,)),
        )
    )
    for events in [
        (_EXTRA,),
        (
            replace(_EXTRA, hours=D(5)),
            replace(_EXTRA, hours=D(5), event_date=date(2026, 3, 12)),
        ),
    ]:
        result = engine.calculate_period(
            replace(_REQUEST, facts=PeriodFacts(events=events))
        )
        cash = result.closing_state.cash
        assessed = _decisions(result)
        assert cash.earnings.nurse_overtime_taxed == D("150.58")
        assert cash.earnings.gross - base.closing_state.cash.earnings.gross == D(
            "165.84"
        )
        assert (
            cash.earnings.inps_employee
            == ordinary.closing_state.cash.earnings.inps_employee
            == D("226.69")
        )
        assert cash.earnings.taxable == base.closing_state.cash.earnings.taxable
        assert cash.tax.irpef == base.closing_state.cash.tax.irpef == D("219.64")
        assert ordinary.closing_state.cash.tax.irpef - cash.tax.irpef == D("35.80")
        assert all(d.inputs["f24_ep_code"] == "176E" for d in assessed)
        assert sum(d.amount for d in assessed if d.amount is not None) == D("7.53")
        (f24,) = (
            line
            for line in result.remittance_summary()
            if line.remittance_code == "1069"
        )
        assert f24.amount == D("7.53")


def test_only_the_credit_capacity_test_reads_substitute_income() -> None:
    """The net base is included this month and carried across payment runs."""
    engine = PayrollEngine.bundled()
    march = engine.calculate_period(
        replace(_REQUEST, facts=PeriodFacts(events=(_EXTRA,)))
    )
    april = engine.calculate_period(
        replace(
            _REQUEST,
            run=PayrollRun.regular(2026, 4),
            payment_date=date(2026, 4, 28),
            opening_state=march.closing_state,
        )
    )
    for result in (march, april):
        (credit,) = (
            d for d in result.decisions if d.capability == "trattamento_integrativo"
        )
        assert credit.inputs["substitute_income"] == D("150.58")
        assert D(str(credit.inputs["tested_irpef_gross"])) > D(
            str(credit.inputs["irpef_gross"])
        )


@pytest.mark.parametrize(
    ("declaration", "reason"),
    [
        (None, "private_nurse_overtime_unknown"),
        (False, "nurse_overtime_not_eligible"),
        (True, "requirements_met"),
    ],
)
def test_private_employment_declaration(declaration: bool | None, reason: str) -> None:
    """One combined declaration resolves nurse status and accreditation."""
    result = PayrollEngine.bundled().calculate_period(
        replace(
            _REQUEST,
            employment=replace(_PRIVATE, private_nurse_overtime=declaration),
            facts=PeriodFacts(events=(_EXTRA,)),
        )
    )
    (decision,) = _decisions(result)
    assert decision.reason_code == reason
    assert bool(result.closing_state.cash.earnings.nurse_overtime_taxed) is bool(
        declaration
    )
    notices = [
        i for i in result.notices if i.code == "nurse_overtime_eligibility_unknown"
    ]
    assert len(notices) == (1 if declaration is None else 0)
    assert all(
        i.fact is None and "Employment.private_nurse_overtime" in i.message
        for i in notices
    )
    assert all(b.detail != "private_nurse_overtime" for b in result.assurance.blockers)


@pytest.mark.parametrize(
    ("level", "declaration", "notice", "substitute_tax", "irpef"),
    [
        ("D3", None, False, "0.00", "93.37"),
        ("D2", None, True, "0.00", "59.58"),
        ("D2", False, False, "0.00", "59.58"),
        ("D3", True, False, "1.16", "87.87"),
    ],
)
def test_cooperative_overtime_is_payable(
    level: str, declaration: bool | None, notice: bool, substitute_tax: str, irpef: str
) -> None:
    """The signed levels limit notices, and a declaration takes precedence."""
    employment = replace(
        CONCIA_D2,
        ccnl_id="cooperative-sociali",
        level_code=level,
        roles=frozenset(),
        private_nurse_overtime=declaration,
    )
    result = PayrollEngine.bundled().calculate_period(
        _january(employment, events=(OvertimeEvent(date(2026, 1, 15), D(2)),))
    )
    assert result.is_payable
    assert (
        any(n.code == "nurse_overtime_eligibility_unknown" for n in result.notices)
        is notice
    )
    (decision,) = _decisions(result)
    assert decision.amount == D(substitute_tax)
    assert result.closing_state.cash.tax.irpef == D(irpef)


@pytest.mark.parametrize(
    "event",
    [
        NightShiftEvent(_DAY, supplement_amount=D(100)),
        HolidayWorkEvent(_DAY, supplement_amount=D(100)),
        replace(
            _EXTRA,
            kind=OvertimeKind.SUPPLEMENTARY,
            hourly_rate=D(20),
            multiplier=D("1.25"),
        ),
    ],
)
def test_other_pay_is_not_nurses_overtime(
    event: NightShiftEvent | HolidayWorkEvent | OvertimeEvent,
) -> None:
    """A shift premium or supplementary part-time hours do not qualify."""
    result = PayrollEngine.bundled().calculate_period(
        replace(
            _REQUEST,
            facts=PeriodFacts(events=(event,)),
        )
    )
    assert not _decisions(result)


@pytest.mark.parametrize(
    ("event", "gross", "paid"),
    [
        (_EXTRA, D(100), True),
        (_EXTRA, D(0), False),
        (replace(_EXTRA, banked=True), D(10), False),
        (replace(_EXTRA, kind=OvertimeKind.SUPPLEMENTARY_NIGHT), D(100), False),
        (object(), D(100), False),
    ],
)
def test_cash_overtime_filter(event: object, gross: D, paid: bool) -> None:
    """Only a positive cash overtime item enters the assessment."""
    assert _paid_overtime(event, gross) is paid


@pytest.mark.parametrize(
    ("coverage", "roles", "year", "reason"),
    [
        ("ssn", frozenset({"infermiere"}), 2024, "regime_not_in_force"),
        ("ssn", frozenset({"infermiere"}), 2025, "requirements_met"),
        (
            "ssn",
            frozenset({"assistente_infermiere"}),
            2026,
            "nurse_overtime_not_eligible",
        ),
        ("accredited_private", frozenset(), 2025, "regime_not_in_force"),
        ("accredited_private", frozenset(), 2027, "private_nurse_overtime_unknown"),
        (None, frozenset(), 2026, "not_covered"),
    ],
)
def test_statutory_year_and_roles(
    coverage: NurseOvertimeCoverage | None,
    roles: frozenset[str],
    year: int,
    reason: str,
) -> None:
    """Coverage checks the fiscal year and does not infer a nurse from level alone."""
    request = replace(
        _REQUEST, employment=replace(_PUBLIC, roles=roles)
    ).calculation_request()
    regimes = load_variable_pay_rules(max(year, 2026)).nurse_overtime
    regime, facts = nurse_regime(
        load_ccnl(_PUBLIC.ccnl_id).parameters.model_copy(
            update={"nurse_overtime": coverage}
        ),
        regimes,
        request,
        RegimeFacts(),
    )
    if coverage is None:
        assert regime is None
        assert reason == "not_covered"
        return
    assert regime is not None
    facts = replace(facts, sector=regime.required_sector)
    assessment = assess_regime(regime, facts, D(10_000), year)
    assert assessment.reason_code == reason
    assert assessment.eligible_amount == (
        D(10_000) if reason == "requirements_met" else D(0)
    )


@pytest.mark.parametrize(
    ("regime_loaded", "levels", "declared", "expected"),
    [
        (False, ("D",), True, None),
        (True, (), None, None),
        (True, ("D",), None, None),
        (True, ("C",), None, False),
        (True, ("C",), False, False),
        (True, ("C",), True, True),
    ],
)
def test_private_regime_selection(
    regime_loaded: bool,
    levels: tuple[str, ...],
    declared: bool | None,
    expected: bool | None,
) -> None:
    """The level restricts only notices, never an explicit declaration."""
    request = replace(
        _REQUEST, employment=replace(_PRIVATE, private_nurse_overtime=declared)
    ).calculation_request()
    regimes = load_variable_pay_rules(2026).nurse_overtime if regime_loaded else {}
    regime, facts = nurse_regime(
        load_ccnl(_PRIVATE.ccnl_id).parameters.model_copy(
            update={"nurse_overtime_levels": levels}
        ),
        regimes,
        request,
        RegimeFacts(),
    )
    assert regime is regimes.get("accredited_private")
    assert facts.nurse_overtime is expected


def test_net_basis_rounds_contributions_before_subtracting() -> None:
    """The allocation retains cents until the employee share is rounded."""
    assert NurseOvertimeBasis(D("0.092")).net(D("165.84")) == D("150.58")
    assert NurseOvertimeBasis().net(D("165.84")) == D("165.84")


@pytest.mark.parametrize(
    ("overtime", "base", "contributions", "rate"),
    [
        ("165.84", "2464.05", "226.69", D("226.69") / D(2464)),
        ("165.84", "165.84", "15.26", D("15.26") / D("165.84")),
        ("0.20", "0.30", "0.02", D("0.10")),
        ("0.20", "0.30", "0.25", D(1)),
    ],
)
def test_contribution_rate(
    overtime: str,
    base: str,
    contributions: str,
    rate: Decimal,
) -> None:
    """Use actual worker contributions and the same rounding as the PdR split."""
    assert (
        nurse_contribution_rate(D(overtime), D(base), D(contributions), whole_euro=True)
        == rate
    )


def test_direct_assessment_defers_tax_until_contributions_are_known() -> None:
    """The first pass identifies the gross; only the second can post tax."""
    regime, facts = nurse_regime(
        load_ccnl(_PUBLIC.ccnl_id).parameters,
        load_variable_pay_rules(2026).nurse_overtime,
        _REQUEST.calculation_request(),
        RegimeFacts(),
    )
    assert regime is not None
    ctx = _EventHandlerCtx(
        evt_id="overtime",
        cp=CompetencePeriod(year=2026, month=3),
        payment_date=_REQUEST.payment_date,
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=_DAY),
        fringe_threshold=FringeThreshold(
            D(1000), False, D(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=D(0),
        cumulative_taxed=D(0),
        worker_facts=facts,
    )
    preliminary = _nurse_outcome(regime, ctx, D(100), "overtime_earning", "policy")
    assert preliminary.nurse_overtime_gross == preliminary.ordinary_amount == D(100)
    assert preliminary.nurse_overtime_taxed == 0
    assert preliminary.intents == ()
    posted = _nurse_outcome(
        regime,
        replace(ctx, nurse_overtime_basis=NurseOvertimeBasis(D("0.10"))),
        D(100),
        "overtime_earning",
        "policy",
    )
    assert posted.ordinary_amount == D(10)
    assert posted.nurse_overtime_taxed == D(90)
    assert posted.intents == _post_tax(
        ctx, regime, D("4.50"), "overtime_earning", "policy"
    )
    (intent,) = posted.intents
    assert intent.amount == D("4.50")
    assert intent.remittance_code == "1069"
    assert _post_tax(ctx, regime, D(0), "overtime_earning", "policy") == ()


def test_uncapped_tax_bases_do_not_share_a_counter() -> None:
    """Renewals and nurses' overtime retain their own net or gross amounts."""
    cap = RegimeCapAccount()
    acc = _EventAccumulator(D(0), D(0), cap, cap)
    acc._add_substitute_pay(
        EventEffect(
            renewal_taxed=D(70),
            nurse_overtime_gross=D(100),
            nurse_overtime_taxed=D(90),
        )
    )
    acc._add_substitute_pay(
        EventEffect(nurse_overtime_gross=D(50), nurse_overtime_taxed=D(45))
    )
    assert (acc.renewal_taxed, acc.nurse_overtime_gross, acc.nurse_overtime_taxed) == (
        D(70),
        D(150),
        D(135),
    )


@pytest.mark.parametrize(("day", "tax_year"), [(12, "2026"), (13, "2027")])
def test_payment_year_uses_the_january_cutoff(day: int, tax_year: str) -> None:
    """The same December hours can be taxed in either payment tax year."""
    result = PayrollEngine.bundled().calculate_period(
        replace(
            _REQUEST,
            run=PayrollRun.regular(2026, 12),
            payment_date=date(2027, 1, day),
            facts=PeriodFacts(events=(replace(_EXTRA, event_date=date(2026, 12, 4)),)),
        )
    )
    (decision,) = _decisions(result)
    assert decision.inputs["tax_year"] == tax_year
    assert decision.reason_code == "requirements_met"


def test_migration_adds_a_zero_nurse_balance() -> None:
    """Earlier cash states had no taxed nurses' overtime balance."""
    tree: dict[str, object] = {
        "fields": {"cash": {"fields": {"earnings": {"fields": {}}}}},
    }
    assert STATE_MIGRATIONS[32](tree) == {
        "fields": {
            "cash": {
                "fields": {
                    "earnings": {
                        "fields": {
                            "nurse_overtime_taxed": {"$decimal": "0"},
                        }
                    }
                }
            }
        },
    }
    assert tree == {"fields": {"cash": {"fields": {"earnings": {"fields": {}}}}}}
