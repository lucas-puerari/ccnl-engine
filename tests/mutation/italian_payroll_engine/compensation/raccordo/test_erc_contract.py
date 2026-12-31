"""The 19 January 2021 grafici editoriali renewal: ERC follows the 13th.

The annual amount is frozen at the December 2020 snapshot, accrues by
month, and is paid with the Christmas bonus. It enters ordinary INPS and
IRPEF pay but has no incidence on TFR or other contractual institutes.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodInput
from italian_payroll_engine.compensation.raccordo import services
from italian_payroll_engine.compensation.raccordo.services import (
    ERC_UNKNOWN,
    erc_decisions,
    erc_of,
    erc_rules,
    erc_settlement,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import (
    CompetencePeriod,
    RaccordoElementEarning,
)
from italian_payroll_engine.pay_item.treatment.models import EventTreatment
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.legal_scenario


def context_for(
    run: PayrollRun,
    annual: Decimal | None = Decimal("412.50"),
    started_on: date = date(2026, 7, 1),
) -> RunContext:
    """Prepare a grafici editoriali run with an explicit employment start.

    Returns:
        The normalised run context.
    """
    employment = Employment(
        ccnl_id="grafica-editoria-aieg",
        level_code="C1",
        seniority=SeniorityFact.since(
            date(2026, 7, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(started_on=started_on),
        erc_amount=annual,
    )
    period = PeriodInput(
        run=run,
        payment_date=date(2026, 12, 18),
        employment=employment,
        employer=EMPLOYER,
        current_year=employment_only(),
    )
    return build_context(
        period.calculation_request(), bundled_repository(), bundled_policies()
    )


def test_six_months_pay_a_complete_erc_settlement_and_decision() -> None:
    """2021 renewal: July to December pays 412.50 x 6 / 12 = EUR 206.25."""
    ctx = context_for(PayrollRun.thirteenth(2026, 12))
    amount = Decimal("206.25")
    item_id = "erc_2026-12-thirteenth"
    cp = CompetencePeriod(year=2026, month=12)
    clause = ctx.contract.ccnl.parameters.raccordo_element
    assert clause is not None
    ruleset = ctx.contract.ccnl.ruleset
    assert ruleset is not None
    assert erc_of(ctx) == Decimal("412.50")
    assert erc_settlement(ctx).items == (
        RaccordoElementEarning(
            item_id=item_id,
            competence_period=cp,
            payment_date=date(2026, 12, 18),
            quantity=Decimal(1),
            amount=amount,
            source="Elemento di Raccordo Contrattuale: 6/12",
        ),
    )
    settlement = erc_settlement(ctx)
    assert settlement.entries == (
        LedgerEntry(
            entry_id=item_id,
            source_item_id=item_id,
            pay_item_id=item_id,
            pay_item_kind="raccordo_element_earning",
            competence_period=cp,
            payment_date=date(2026, 12, 18),
            account=AccountKind.CASH_EARNINGS,
            amount=amount,
            policy_decision_id="it/earning/raccordo_element",
        ),
    )
    assert settlement.inps_base == amount
    assert settlement.irpef_base == amount
    assert settlement.tfr_base == 0
    assert settlement.issues == ()
    assert settlement.renewal_taxed == 0
    assert settlement.renewal is None
    assert erc_decisions(ctx) == (
        CalculationDecision(
            capability="base_salary",
            status=CalculationStatus.FINAL,
            reason_code="erc_paid",
            rule=f"{ruleset.id}:raccordo_element",
            rule_version=ruleset.version,
            inputs={"months": "6", "annual": Decimal("412.50")},
            source=clause.provenance.location,
            amount=amount,
        ),
    )
    assert erc_rules(ctx) == ((f"{ruleset.id}:raccordo_element", clause.provenance),)


def test_missing_snapshot_is_provisional_and_never_posted() -> None:
    """2021 renewal: hired 31 December 2020, unstated ERC has no known euro value."""
    ctx = context_for(PayrollRun.thirteenth(2026, 12), None, date(2020, 12, 31))
    clause = ctx.contract.ccnl.parameters.raccordo_element
    ruleset = ctx.contract.ccnl.ruleset
    assert clause is not None
    assert ruleset is not None
    assert erc_of(ctx) is None
    settlement = erc_settlement(ctx)
    assert settlement.items == ()
    assert settlement.entries == ()
    assert settlement.inps_base == settlement.irpef_base == settlement.tfr_base == 0
    assert settlement.issues == (ERC_UNKNOWN,)
    assert erc_decisions(ctx) == (
        CalculationDecision(
            capability="base_salary",
            status=CalculationStatus.PROVISIONAL,
            reason_code="required_fact_missing",
            rule=f"{ruleset.id}:raccordo_element",
            rule_version=ruleset.version,
            inputs={"months": "12"},
            source=clause.provenance.location,
            amount=None,
        ),
    )
    assert erc_rules(ctx) == ((f"{ruleset.id}:raccordo_element", clause.provenance),)


def test_no_thirteenth_means_no_erc_even_if_the_snapshot_is_stated() -> None:
    """2021 renewal: a regular November run pays zero of the December ERC."""
    ctx = context_for(PayrollRun.regular(2026, 11))
    assert erc_settlement(ctx).items == ()
    assert erc_settlement(ctx).entries == ()
    assert erc_decisions(ctx) == ()
    assert erc_rules(ctx) == ()


def test_erc_rule_without_ruleset_uses_the_competence_year(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """2021 renewal: six twelfths of EUR 412.50 in 2026 cites the 2026 rule."""
    ctx = context_for(PayrollRun.thirteenth(2026, 12))
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract,
            ccnl=ctx.contract.ccnl.model_copy(update={"ruleset": None}),
        ),
    )
    (decision,) = erc_decisions(ctx)
    assert decision.rule == "ccnl/grafica-editoria-aieg:raccordo_element"
    assert decision.rule_version == "2026"
    assert decision.amount == Decimal("206.25")
    rule_id = Mock(wraps=_ccnl_rule)
    monkeypatch.setattr(services, "_ccnl_rule", rule_id)
    (rule,) = erc_rules(ctx)
    rule_id.assert_called_once_with(ctx.contract.ccnl, 2026)
    clause = ctx.contract.ccnl.parameters.raccordo_element
    assert clause is not None
    assert rule == ("ccnl/grafica-editoria-aieg:raccordo_element", clause.provenance)


def test_erc_settlement_routes_each_basis_independently(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Six twelfths of 412.50 stays cash even with only the TFR axis enabled."""
    ctx = context_for(PayrollRun.thirteenth(2026, 12))
    monkeypatch.setattr(
        services,
        "_treatment_from_resolution",
        Mock(
            return_value=EventTreatment(inps=False, tfr=True, irpef=False),
        ),
    )
    settlement = erc_settlement(ctx)
    assert (settlement.inps_base, settlement.tfr_base, settlement.irpef_base) == (
        Decimal(0),
        Decimal("206.25"),
        Decimal(0),
    )
    (item,) = settlement.items
    (entry,) = settlement.entries
    assert item.amount == entry.amount == Decimal("206.25")
    assert entry.policy_decision_id == "it/earning/raccordo_element"


def test_hired_after_snapshot_has_zero_erc_without_missing_fact() -> None:
    """2021 renewal: July 2026 hire owns no December 2020 ERC, hence EUR 0."""
    ctx = context_for(PayrollRun.thirteenth(2026, 12), None)
    assert erc_of(ctx) == 0
    assert erc_settlement(ctx).items == ()
    assert erc_settlement(ctx).issues == ()
    (decision,) = erc_decisions(ctx)
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "erc_paid"
    assert dict(decision.inputs) == {"months": "6", "annual": Decimal(0)}
    assert decision.amount == 0
