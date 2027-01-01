"""The decisions of the base stages of a run.

Commercio (Confcommercio) level 4 in January 2026: paga base 1,257.46,
contingenza with EDR 524.22 and terzo elemento 2.07, 1,783.75 a month.  The
TFR quota is that pay over 13.5 = 132.13, less the additional IVS of 0.50%
on the base of 1,784 whole euro = 8.92, 123.21.  Fourteen monthly pays, so
fourteen withholding slots.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    EmploymentSector,
    PublicEndOfService,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.decision import services
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
)
from italian_payroll_engine.period.step.services import run_amounts, run_events
from tests.integration.italian_payroll_engine.period.degraded import (
    DEGRADED,
    DegradedRepository,
    without_daily_quota,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

if TYPE_CHECKING:
    from italian_payroll_engine import Employment
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

_ENGINE = PayrollEngine.bundled()
_REPO = bundled_repository()
_CCNL = _REPO.load_ccnl("commercio-confcommercio")


def _decisions(employment: Employment) -> dict[str, CalculationDecision]:
    result = _ENGINE.calculate_period(period(employment, 1))
    return {d.capability: d for d in result.decisions}


_COMMERCIO = _decisions(commercio_l4())


def test_the_pay_chain_records_the_level_and_each_element() -> None:
    """The minimo, the two allowances by code and their sum."""
    decision = _COMMERCIO["base_salary"]
    assert dict(decision.inputs) == {
        "level": "4",
        "run_kind": "regular",
        "minimum": Decimal("1257.46"),
        "seniority": Decimal(0),
        "allowances": Decimal("526.29"),
        "allowance_codes": "CONTINGENZA_EDR,TERZO_ELEMENTO_NAZIONALE",
        "apprenticeship": "none",
    }
    assert (decision.reason_code, decision.amount) == (
        "pay_chain_applied",
        Decimal("1783.75"),
    )


def test_the_pay_chain_names_the_rule_of_the_level_and_its_source() -> None:
    """The period of the base salary in force, as the CCNL data source it."""
    decision = _COMMERCIO["base_salary"]
    series = _CCNL.level_by_code("4").base_salary
    in_force = series.period_at(date(2026, 1, 31))
    assert in_force is not None
    provenance: RuleProvenance | None = in_force.provenance
    assert provenance is not None
    assert decision.rule.endswith(f"levels[4].base_salary[{in_force.valid_from}]")
    assert _CCNL.ruleset is not None
    assert decision.rule_version == _CCNL.ruleset.version
    assert decision.source == provenance.location


def test_an_apprentice_chain_says_it_was_scaled() -> None:
    """A C3 apprentice of Federmeccanica has no allowance to list."""
    employment = replace(
        commercio_l4(),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        contract_type=Apprentice(
            36, track="professionalizzante_36", hired_on_unemployment_benefit=False
        ),
    )
    inputs = _decisions(employment)["base_salary"].inputs
    assert (inputs["apprenticeship"], inputs["allowance_codes"]) == (
        "apprenticeship_scaling",
        "none",
    )


def test_a_private_tfr_is_the_pay_over_the_divisor() -> None:
    """1,783.75 / 13.5 = 132.13, less 8.92 of additional IVS."""
    decision = _COMMERCIO["tfr"]
    assert dict(decision.inputs) == {
        "base": Decimal("1783.75"),
        "in_kind": Decimal(0),
        "accrual_divisor": Decimal("13.5"),
        "quota": Decimal("132.13"),
        "additional_ivs_base": Decimal(1784),
        "additional_ivs_rate": Decimal("0.005"),
        "additional_ivs_deduction": Decimal("8.92"),
        "treasury_fund": "false",
        "account": "tfr_accrual",
        "fund_share": Decimal(0),
    }
    assert decision.amount == Decimal("123.21")


@pytest.mark.parametrize(
    ("regime", "key", "value"),
    [
        (PublicEndOfService.TFR_INPS, "accrual_rate", Decimal("0.0691")),
        (PublicEndOfService.TFS, "accrual_divisor", Decimal("13.5")),
    ],
)
def test_only_a_public_tfr_is_accrued_at_the_public_rate(
    regime: PublicEndOfService, key: str, value: Decimal
) -> None:
    """DPCM 20 December 1999: 6.91% for the TFR kept by INPS; a TFS is not it."""
    employment = replace(
        commercio_l4(),
        ccnl_id="funzioni-centrali-aran",
        level_code="ASSISTENTI",
        sector=EmploymentSector.PUBLIC,
        public_end_of_service=regime,
        tfr_treasury_fund=None,
        employment_period=EmploymentPeriod(date(1999, 3, 1)),
    )
    inputs = _decisions(employment)["tfr"].inputs
    accrual = {k: v for k, v in inputs.items() if k.startswith("accrual_")}
    assert accrual == {key: value}


def test_the_irpef_lists_its_components_and_the_credits_netted_with_it() -> None:
    """The credits in the order of the module, over fourteen slots."""
    decision = _COMMERCIO["irpef"]
    assert decision.rule == "tax/2026/terziario:irpef_brackets"
    assert decision.rule_version == "2026.1"
    assert decision.inputs["withholding_slots"] == "14"
    assert decision.inputs["decisions"] == (
        "family_deductions,ulteriore_detrazione_lavoro,trattamento_integrativo"
    )
    assert set(decision.inputs) == {
        "projected_taxable",
        "irpef_gross",
        "work_deduction",
        "ulteriore_detrazione",
        "withholding_due",
        "withholding_slots",
        "decisions",
    }


def _irpef(
    ordinary: str, *, projected: Decimal | None = Decimal(20_000)
) -> CalculationDecision:
    """Return the IRPEF decision of January with ``ordinary`` tax on the run.

    Returns:
        The decision.
    """
    ctx = build_context(
        period(commercio_l4(), 1).calculation_request(), _REPO, bundled_policies()
    )
    amounts = run_amounts(ctx, run_events(ctx).totals)
    computation = replace(amounts.tax_computation, ordinary_tax=Decimal(ordinary))
    return services._irpef(
        ctx,
        replace(
            amounts,
            tax_computation=computation,
            amounts=replace(amounts.amounts, projected_taxable=projected),
        ),
    )


@pytest.mark.parametrize(
    ("ordinary", "reason"),
    [
        ("0.50", "withheld"),
        ("1.00", "withheld"),
        ("0.00", "nothing_due"),
        ("-0.50", "refunded"),
    ],
)
def test_the_sign_of_the_ordinary_tax_gives_the_reason(
    ordinary: str, reason: str
) -> None:
    """Any tax is withheld and any negative one refunded, none is neither."""
    decision = _irpef(ordinary)
    assert (decision.reason_code, decision.amount) == (reason, Decimal(ordinary))


@pytest.mark.parametrize(
    ("projected", "recorded"), [(None, "none"), (Decimal(0), Decimal(0))]
)
def test_a_run_without_a_projection_records_none(
    projected: Decimal | None, recorded: Decimal | str
) -> None:
    """A projection of zero is not the lack of one."""
    assert _irpef("10", projected=projected).inputs["projected_taxable"] == recorded


def test_a_rule_without_a_source_records_none() -> None:
    """A rule the data does not source has no location to show."""
    decision = services._decision(
        "tfr",
        "accrued",
        ("rule", None),
        "1",
        {},
        None,
        CalculationStatus.FINAL,
    )
    assert decision.source is None


def test_the_tax_version_is_the_one_of_the_ruleset_else_the_year() -> None:
    """The year names the rules of a repository that versions nothing."""
    rules = _REPO.load_year_rules(2026, _CCNL.meta.tax_sector, 50)
    assert services._tax_version(rules) == "2026.1"
    assert services._tax_version(rules.model_copy(update={"ruleset": None})) == "2026"


def test_a_pay_without_a_partial_month_rule_is_provisional() -> None:
    """No daily quota: a March hired on the 15th has no amount."""
    engine = PayrollEngine(repository=DegradedRepository(without_daily_quota))
    employment = replace(
        commercio_l4(EmploymentPeriod(date(2026, 3, 15))),
        ccnl_id=DEGRADED,
        level_code="3",
    )
    result = engine.calculate_period(period(employment, 3))
    (decision,) = (d for d in result.decisions if d.capability == "base_salary")
    assert (decision.status, decision.amount) == (CalculationStatus.PROVISIONAL, None)
