"""Simulation and operational modes, and readiness before and after a run.

Both modes compute the same amounts. ``operational`` adds one
``ruleset_not_verified`` blocker for a draft CCNL ruleset, and nothing else;
``simulation`` reports readiness without
enforcing it.  The readiness a run reports is the one the catalog reports
before any run.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.catalog import RulesetKind, RulesetReadiness
from italian_payroll_engine.inputs import (
    EngineMode,
    Permanent,
    TaxSector,
    WorkerCategory,
)
from italian_payroll_engine.results import BlockerCode
from tests.integration.italian_payroll_engine.catalog.builders import PromotedRepository
from tests.knowledge.italian_payroll_engine.period.builders import (
    CONCIA_D2,
    competence_year,
    regular_run,
)

_SIMULATION = PayrollEngine.bundled()
_OPERATIONAL = PayrollEngine.bundled(mode="operational")
_EMPLOYER = EmployerProfile(headcount=Headcount(50))
_METALMECCANICO = "metalmeccanico-federmeccanica"
#: A draft CCNL: operational mode blocks it.
_DRAFT = "concia-unic"
_EMPLOYMENT = Employment(ccnl_id=_DRAFT, level_code="D2", contract_type=Permanent())


def _june(engine: PayrollEngine) -> PeriodResult:
    return engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=_EMPLOYMENT,
            employer=_EMPLOYER,
        )
    )


def test_default_mode_is_simulation() -> None:
    """An engine built without a mode simulates."""
    assert PayrollEngine.bundled().mode is EngineMode.SIMULATION
    assert PayrollEngine().mode is EngineMode.SIMULATION
    assert _OPERATIONAL.mode is EngineMode.OPERATIONAL
    assert PayrollEngine.bundled(mode=EngineMode.OPERATIONAL).mode is (
        EngineMode.OPERATIONAL
    )


def test_unknown_mode_is_invalid_input() -> None:
    """A mode typo is rejected when the engine is built, not on a run."""
    with pytest.raises(InvalidInputError, match=r"PayrollEngine\.mode must be one of"):
        PayrollEngine.bundled(mode=cast("EngineMode", "production"))


def test_operational_adds_only_the_readiness_blocker() -> None:
    """Same amounts; one more blocker, naming the draft CCNL ruleset."""
    simulated, operational = _june(_SIMULATION), _june(_OPERATIONAL)
    ccnl_id = f"ccnl/{_DRAFT}"

    assert operational.period_net == simulated.period_net
    assert operational.period_gross == simulated.period_gross
    assert operational.rulesets == simulated.rulesets
    (extra,) = set(operational.blockers) - set(simulated.blockers)
    assert (extra.code, extra.feature, extra.detail) == (
        BlockerCode.RULESET_NOT_VERIFIED,
        None,
        ccnl_id,
    )
    assert set(simulated.blockers) <= set(operational.blockers)
    assert simulated.assurance.mode is EngineMode.SIMULATION
    assert operational.assurance.mode is EngineMode.OPERATIONAL
    assert not operational.is_payable


def test_run_reports_the_readiness_the_catalog_reports() -> None:
    """``inspect_ruleset`` before a run equals the CCNL entry of the run."""
    inspected = _SIMULATION.inspect_ruleset(_DRAFT)
    (ccnl,) = [r for r in _june(_SIMULATION).rulesets if r.kind is RulesetKind.CCNL]
    (summary,) = [
        s for s in PayrollEngine.bundled().list_contracts() if s.ccnl_id == _DRAFT
    ]

    assert ccnl == inspected
    assert inspected.readiness is summary.readiness is RulesetReadiness.DRAFT
    assert inspected.source_hash == inspected.identity.source_hash
    assert _SIMULATION.inspect_ruleset(summary.cnel_code) == inspected


def test_tax_and_inps_readiness_is_not_tracked() -> None:
    """Only CCNL rulesets carry a tier; the others say so with ``None``."""
    others = [r for r in _june(_SIMULATION).rulesets if r.kind is not RulesetKind.CCNL]

    assert {r.kind for r in others} >= {RulesetKind.TAX, RulesetKind.INPS}
    assert all(r.readiness is None and not r.readiness_tracked for r in others)


def test_an_operational_year_is_blocked_on_every_run() -> None:
    """Each run of an operational year carries the readiness blocker."""
    year = _OPERATIONAL.calculate_competence_year(
        CompetenceYearPlan(year=2026, employment=_EMPLOYMENT, employer=_EMPLOYER)
    )

    assert year.assurance.mode is EngineMode.OPERATIONAL
    assert all(r.mode is EngineMode.OPERATIONAL for r in year.period_results)
    assert all(
        any(b.code is BlockerCode.RULESET_NOT_VERIFIED for b in r.blockers)
        for r in year.period_results
    )
    assert not year.is_payable


def test_the_levels_of_a_contract_are_listed_by_slug_or_cnel_code() -> None:
    """A slug and the CNEL code of the same CCNL list the same levels."""
    engine = PayrollEngine.bundled()

    assert engine.list_levels("metalmeccanico-federmeccanica") == (
        engine.list_levels("C011")
    )


def test_a_draft_ccnl_is_payable_only_in_simulation() -> None:
    """Concia UNIC is draft: its explicit D2 year pays in simulation only.

    Operational mode adds the one readiness blocker of the CCNL ruleset,
    its only blocker.
    """
    simulated = _SIMULATION.calculate_competence_year(competence_year())
    operational = _OPERATIONAL.calculate_competence_year(competence_year())

    readiness = {r.readiness for r in simulated.rulesets if r.kind is RulesetKind.CCNL}
    assert readiness == {RulesetReadiness.DRAFT}
    assert not simulated.blockers
    assert all(r.is_payable for r in simulated.period_results)
    assert not operational.is_net_pay_payable
    assert not operational.is_employer_cost_complete
    assert {(b.code, b.detail) for b in operational.blockers} == {
        (BlockerCode.RULESET_NOT_VERIFIED, "ccnl/concia-unic"),
    }


def test_an_ai_verified_ccnl_pays_its_net_and_employer_cost() -> None:
    """Metalmeccanico C3 is AI verified: a fully stated run is payable.

    This bundled CCNL is draft until it is complete, so the repository
    promotes it.  Its L2 rules (INPS of industria, apprentices, TFR) were
    verified for 2026 and a real payslip (p23) is its reference case.
    mètaSalute and the flexible benefits the employer owes for every worker
    are modelled (``parameters.health_funds``), so the employer cost is
    complete too.
    """
    engine = PayrollEngine(
        repository=PromotedRepository(_METALMECCANICO), mode="operational"
    )
    employment = replace(
        CONCIA_D2,
        ccnl_id=_METALMECCANICO,
        level_code="C3",
        category=WorkerCategory.OPERAIO,
    )
    result = engine.calculate_period(regular_run(1, employment=employment))
    (ccnl,) = [r for r in result.rulesets if r.kind is RulesetKind.CCNL]

    assert ccnl.readiness is RulesetReadiness.AI_VERIFIED
    assert result.is_net_pay_payable
    assert result.is_employer_cost_complete
    assert result.blockers == ()
    assert result.is_payable


def _logistica(sector: TaxSector | None) -> PeriodResult:
    employment = Employment(
        ccnl_id="logistica-trasporto-confetra",
        roles=frozenset(),
        level_code="3S",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Permanent(),
    )
    return _SIMULATION.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=employment,
            employer=replace(_EMPLOYER, inps_sector=sector),
        )
    )


def _employer_inps(result: PeriodResult) -> Decimal:
    entries = result.ledger_entries
    return sum(
        (e.amount for e in entries if e.account == "employer_contributions"),
        Decimal(0),
    )


def test_a_logistica_run_needs_the_inps_sector_of_the_employer() -> None:
    """Autotrasporto is industria, a spedizioniere terziario (INPS manual)."""
    unstated = _logistica(None)
    industria = _logistica(TaxSector.INDUSTRIA)
    terziario = _logistica(TaxSector.TERZIARIO)

    def facts(result: PeriodResult) -> set[str]:
        missing = BlockerCode.MISSING_FACT
        return {b.detail for b in result.blockers if b.code is missing}

    assert "inps_sector" in facts(unstated)
    assert "inps_sector" not in facts(industria) | facts(terziario)
    assert "logistica-trasporto-confetra/inps_employer_class_unconfirmed" not in {
        b.detail for b in unstated.blockers
    }
    assert _employer_inps(unstated) == _employer_inps(industria)
    #: Terziario above 15 employees: 30.11333% of the INPS base, the gross
    #: to the euro, the IVS and the other shares each taken to cents.
    #: Both add the 10% INPS solidarity on the Sanilog share (art. 51: EUR
    #: 150 a year, 12.50 a month), owed whatever funds the employer states.
    base = terziario.period_gross.quantize(Decimal(1))
    solidarity = Decimal("1.25")
    expected = base * Decimal("0.3011333") + solidarity
    assert abs(_employer_inps(terziario) - expected) <= Decimal("0.01")
    #: Industria impiegati from 16 to 50 employees: 29.06%.
    industria_expected = base * Decimal("0.2906") + solidarity
    assert abs(_employer_inps(industria) - industria_expected) <= Decimal("0.01")
