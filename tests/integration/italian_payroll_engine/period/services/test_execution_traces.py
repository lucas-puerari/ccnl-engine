"""Capability traces follow what a run executed, not what the request holds."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.cash.account.models import FringeYtd
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.capability.results import CapabilityGapKind
from italian_payroll_engine.capability.trace.models import TraceState
from italian_payroll_engine.capability.trace.services import build_traces
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.rules import (
    worker_category_decision,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.context.models import EffectiveDateContext
from italian_payroll_engine.event.allocation.services import _process_events
from italian_payroll_engine.event.facade import (
    BonusEvent,
    OvertimeEvent,
    WelfareEvent,
    WorkEvent,
)
from italian_payroll_engine.family.inputs import (
    DependentRelationship,
    FamilyComposition,
)
from italian_payroll_engine.inputs import NoPensionFund
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.year.competence.services import (
    calculate_competence_year,
)
from tests.integration.italian_payroll_engine.family.builders import (
    declared_dependent,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.unit.italian_payroll_engine.builders import year_plan
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.period.results import PeriodResult

_D = Decimal
_YEAR = 2026
_DATE = date(_YEAR, 1, 15)
_PAYMENT = date(_YEAR, 1, 28)
_METALMECCANICO = "metalmeccanico-federmeccanica"
_COMMERCIO = "commercio-confcommercio"
_FISE = "servizi-postali-appalto-fise"
_RESOLVER = load_policy_resolver()
_PDR = load_variable_pay_rules(_YEAR).pdr
_FRINGE = fringe_threshold_of(
    load_variable_pay_rules(_YEAR).fringe_benefit, _YEAR, with_children=False
)


def _run(
    ccnl_id: str = _METALMECCANICO, level_code: str = "C3", **kwargs: object
) -> PeriodResult:
    request = PeriodCalculationRequest(
        pension_fund=NoPensionFund(),
        period_id=PeriodId(year=_YEAR, month=1),
        payment_date=_PAYMENT,
        ccnl_id=ccnl_id,
        level_code=level_code,
        employer=kwargs.pop("employer", EmployerProfile(headcount=Headcount(50))),  # type: ignore[arg-type]
        opening_state=kwargs.pop("opening_state", PeriodState.zero()),  # type: ignore[arg-type]
        **kwargs,  # type: ignore[arg-type]
    )
    return calculate_period(request, resolver=_RESOLVER, repo=bundled_repository())


def _decisions(result: PeriodResult, capability: str) -> list[CalculationDecision]:
    return [d for d in result.decisions if d.capability == capability]


def _executed(*events: WorkEvent) -> frozenset[str]:
    totals, _, _ = _process_events(
        events,
        event_context(
            CompetencePeriod(year=_YEAR, month=1),
            _PAYMENT,
            _RESOLVER,
            PolicyContext(year=_YEAR, as_of=date(_YEAR, 1, 1)),
            _FRINGE,
        ),
        "t",
        EffectiveDateContext.from_period(_YEAR, 1, _PAYMENT),
    )
    return totals.executed_features


class TestEventExecution:
    """An event feature is computed only when its handler had an effect."""

    def test_event_without_effect_is_not_computed(self) -> None:
        """A zero welfare event is present in the request but did nothing."""
        executed = _executed(WelfareEvent(event_date=_DATE, amount=_D(0)))
        assert executed == frozenset()
        states = {t.feature: t.state for t in build_traces((), executed)}
        assert states["welfare"] is TraceState.SKIPPED

    def test_event_with_effect_is_computed(self) -> None:
        """A posted welfare event computes its feature and only that one."""
        executed = _executed(
            WelfareEvent(event_date=_DATE, amount=_D(0)),
            OvertimeEvent(
                event_date=_DATE, hours=_D(2), hourly_rate=_D(15), multiplier=_D(1)
            ),
        )
        assert executed == frozenset({"overtime"})

    def test_bonus_has_no_event_feature(self) -> None:
        """A bonus is traced through its PdR decision, not as an event."""
        assert _executed(BonusEvent(event_date=_DATE, amount=_D(500))) == frozenset()


class TestTaxCreditDecisions:
    """The run records the trattamento and ulteriore detrazione decisions."""

    def test_credits_decided_on_every_run(self) -> None:
        """Both credits are decided, with the reason of their amount."""
        result = _run()
        (ulteriore,) = _decisions(result, "ulteriore_detrazione_lavoro")
        (trattamento,) = _decisions(result, "trattamento_integrativo")
        assert ulteriore.reason_code == "full_amount"
        assert trattamento.reason_code in {
            "deductions_above_irpef",
            "deductions_not_above_irpef",
        }
        credit = sum(
            (
                c.amount
                for c in result.tax_computation.components
                if c.name == "trattamento_integrativo"
            ),
            _D(0),
        )
        assert trattamento.amount == credit


class TestWorkerCategoryDecision:
    """The category used and its origin are recorded."""

    def test_declared_category(self) -> None:
        """A category declared on an open level has origin ``declared``."""
        result = _run(
            _FISE,
            "2",
            category=WorkerCategory.IMPIEGATO,
            seniority=new_hire(),
        )
        (decision,) = _decisions(result, "worker_category")
        assert decision.reason_code == "declared"
        assert decision.inputs["category"] == "impiegato"
        assert decision.inputs["declared"] == "impiegato"

    @pytest.mark.census("commercio-confcommercio")
    def test_category_fixed_by_level(self) -> None:
        """A single-category level fixes the category without a declaration."""
        (decision,) = _decisions(_run(_COMMERCIO, "Q"), "worker_category")
        assert decision.reason_code == "fixed_by_level"
        assert decision.inputs == {
            "category": "quadro",
            "declared": "none",
            "level": "Q",
        }

    @pytest.mark.census("commercio-confcommercio")
    def test_no_category_used_takes_no_decision(self) -> None:
        """Without a category nothing is decided."""
        assert _decisions(_run(_COMMERCIO, "4"), "worker_category") == []

    def test_ccnl_without_ruleset_is_versioned_by_year(self) -> None:
        """The CCNL slug and the year identify the rule without a ruleset."""
        ccnl = load_ccnl(_COMMERCIO).model_copy(update={"ruleset": None})
        decision = worker_category_decision(
            ccnl, ccnl.level_by_code("Q"), None, WorkerCategory.QUADRO, _YEAR
        )
        assert decision is not None
        assert decision.rule == f"ccnl/{ccnl.meta.ccnl_id}"
        assert decision.rule_version == "2026"


class TestFamilyDeductionDecision:
    """Family deductions are decided only with a family composition."""

    def test_deductions_applied(self) -> None:
        """A dependent spouse yields a positive annual deduction."""
        family = FamilyComposition(
            dependents=(declared_dependent(relationship=DependentRelationship.SPOUSE),)
        )
        (decision,) = _decisions(
            _run(family_composition=family, current_year=employment_only()),
            "family_deductions",
        )
        assert decision.reason_code == "deductions_applied"
        assert decision.amount is not None
        assert decision.amount > 0

    def test_no_dependents(self) -> None:
        """An empty family composition decides a zero deduction."""
        (decision,) = _decisions(
            _run(family_composition=FamilyComposition()), "family_deductions"
        )
        assert decision.reason_code == "no_deduction_due"
        assert decision.amount == _D(0)

    def test_no_composition_takes_no_decision(self) -> None:
        """Without a family composition nothing is decided."""
        assert _decisions(_run(), "family_deductions") == []


class TestPdrDecision:
    """The PdR substitute tax is decided only for a bonus routed to it."""

    _BONUS = BonusEvent(event_date=_DATE, amount=_D(1000), kind="productivity_bonus")
    _PRIOR = PriorYearTaxFacts(employment_income=_D(30000))

    def test_substitute_tax_applied(self) -> None:
        """An eligible productivity bonus records the substitute tax."""
        (decision,) = _decisions(
            _run(events=(self._BONUS,), prior_year=self._PRIOR), "bonus_pdr"
        )
        assert decision.reason_code == "substitute_tax_applied"
        # 1,000 less the 94.90 of employee INPS at 9.49% (AdE circ. 28/E/2016).
        assert decision.inputs["eligible_amount"] == _D("905.10")
        assert decision.amount == round(_D("905.10") * _PDR.flat_tax_rate, 2)

    def test_annual_limit_reached(self) -> None:
        """A bonus over an exhausted annual limit decides a zero tax."""
        opening = PeriodState(cash=TaxCashState(fringe=FringeYtd(pdr=_PDR.max_amount)))
        (decision,) = _decisions(
            _run(events=(self._BONUS,), opening_state=opening, prior_year=self._PRIOR),
            "bonus_pdr",
        )
        assert decision.reason_code == "annual_limit_reached"
        assert decision.amount == _D(0)
        assert decision.inputs["ordinary_amount"] == _D("905.10")

    def test_no_bonus_takes_no_decision(self) -> None:
        """Without a bonus routed to the substitute tax nothing is decided."""
        assert _decisions(_run(), "bonus_pdr") == []


class TestReportGaps:
    """The capability report flags a capability that could not decide."""

    def test_unknown_surtax_table_is_an_unresolved_gap(self) -> None:
        """An unknown surtax table is a gap, not a computed capability."""
        result = _run(regione="IT-99", comune_belfiore="Z999")
        unresolved = {
            g.feature
            for g in result.capability_report.gaps
            if g.kind is CapabilityGapKind.UNRESOLVED
        }
        assert unresolved == {"addizionale_regionale", "addizionale_comunale"}

    def test_known_surtax_tables_are_not_gaps(self) -> None:
        """Known tables keep the surtax out of the gaps."""
        result = _run(regione="IT-45", comune_belfiore="F257")
        features = {g.feature for g in result.capability_report.gaps}
        assert not features & {"addizionale_regionale", "addizionale_comunale"}


class TestYearDecisions:
    """The year result exposes the decisions of its runs."""

    def test_year_decisions_concatenate_runs(self) -> None:
        """Year decisions are the run decisions in payment order."""
        year = calculate_competence_year(
            year_plan(_YEAR, _METALMECCANICO, "C3"),
            resolver=_RESOLVER,
            repo=bundled_repository(),
        )
        runs = year.period_results
        assert year.decisions == tuple(d for r in runs for d in r.decisions)
        # Five base stages (pay chain, INPS worker and employer, TFR, IRPEF)
        # and three credits (ulteriore detrazione, trattamento, somma esente),
        # the IVS massimale eligibility, the INAIL premium the plan's employer
        # rules out, the seniority, the worker category
        # that picks the industria employer rate, the two surtaxes left
        # undetermined by the residence the plan omits, the renewal regime on
        # the minimo (waived by the plan) from the first tranche of the renewal
        # of 22 November 2025 in June, so not in the five runs before, the
        # pension fund
        # (Cometa, the enrolment unknown in the plan), plus the ratei
        # counted by the tredicesima run and the TFR revaluation of the
        # December run (zero: a worker hired in the year has no fund to
        # revalue).
        before_the_renewal = 5
        # mètaSalute on each of the 12 monthly runs, the flexible benefits on
        # the February run, MetApprendo on the April run.
        funds = 12 + 1 + 1
        # 4 October and 1 November, listed by the clause (art. 9) and on a
        # Sunday in 2026.
        sunday_holidays = 2
        # The PAR of 2024 left in the conto ore, paid in December (art. 5):
        # incomplete, the plan imports no leave history.
        conto_ore = 1
        assert len(year.decisions) == (
            16 * len(runs)
            + 2
            - before_the_renewal
            + funds
            + sunday_holidays
            + conto_ore
        )
