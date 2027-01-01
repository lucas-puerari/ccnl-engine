"""Rule identifiers and records reported for a real payroll context."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.capability.rule.services import (
    _family_rules,
    _in_force,
    _pension_rules,
    _standby_rules,
    _surtax_rules,
    contract_rules,
    tax_rules,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import PublicEndOfService
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm, Permanent
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.context.services import RunContext
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId


def _context(**kwargs: object) -> RunContext:
    """Build a real March payroll context from bundled rules.

    Returns:
        The normalized payroll context.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        **kwargs,  # type: ignore[arg-type]
    )
    return build_context(request, bundled_repository(), bundled_policies())


def test_salary_reports_active_extra_month_period() -> None:
    """The active additional-month period is included in salary rules."""
    ctx = _context()
    ccnl = ctx.contract.ccnl
    assert ccnl.ruleset is not None
    period = ccnl.parameters.additional_months.period_at(ctx.contract.tctx.competence)
    assert period is not None
    assert (
        f"{ccnl.ruleset.id}:additional_months[{period.valid_from}]",
        period.provenance,
    ) in contract_rules(ctx)["base_salary"]


def test_family_reports_ruleset_identity() -> None:
    """Family deductions report the identity of their own ruleset."""
    ctx = _context()
    rules = ctx.repo.load_family_deduction_rules(ctx.fiscal_year)
    assert rules.ruleset is not None
    assert _family_rules(ctx)[0] == (
        f"{rules.ruleset.id}:spouse",
        rules.spouse.provenance,
    )


def test_standby_reports_record() -> None:
    """Standby reports the CCNL standby block and its source."""
    ctx = _context()
    ccnl = ctx.contract.ccnl
    assert ccnl.ruleset is not None
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.standby_rules is not None
    assert _standby_rules(ctx) == (
        (
            f"{ccnl.ruleset.id}:work_rules.standby_rules",
            ccnl.work_rules.standby_rules.provenance,
        ),
    )


def test_pension_reports_enrolled_fund_period() -> None:
    """The enrolled fund's active rate periods are attributed to that fund."""
    ctx = _context(pension_fund=PensionFundEnrolment("COMETA", Decimal("0.012"), True))
    ccnl = ctx.contract.ccnl
    assert ccnl.ruleset is not None
    fund = next(f for f in ccnl.parameters.employer_funds if f.code == "COMETA")
    key, series = next(
        (key, series)
        for key, series in fund.rate_series()
        if series is not None
        and series.period_at(ctx.contract.tctx.competence) is not None
    )
    assert series is not None
    period = series.period_at(ctx.contract.tctx.competence)
    assert period is not None
    assert (
        f"{ccnl.ruleset.id}:employer_funds[COMETA].{key}[{period.valid_from}]",
        period.provenance or fund.provenance,
    ) in _pension_rules(ctx)


def test_contractual_funds_key_is_present() -> None:
    """Contractual health fund rules have a stable capability key."""
    assert "contractual_funds" in contract_rules(_context())


def test_municipal_surtax_reports_the_belfiore_entry_not_the_region() -> None:
    """The municipal tax of Modena reads F257 and its own municipal source."""
    ctx = _context(regione="IT-45", comune_belfiore="F257")
    rules = ctx.repo.load_surtax_rules(2026)
    assert rules is not None
    assert rules.municipal_ruleset is not None
    modena = rules.comunale["F257"]
    assert _surtax_rules(ctx, regional=False) == (
        (
            f"{rules.municipal_ruleset.id}:rates[F257]",
            modena.provenance or rules.municipal_provenance,
        ),
    )


def test_no_period_in_force_returns_no_rule() -> None:
    """An absent period is not a one-element period sequence."""
    assert _in_force(None) == ()


@pytest.mark.parametrize(
    ("capability", "location"),
    [
        ("trattamento_integrativo", "trattamento_integrativo"),
        ("ulteriore_detrazione_lavoro", "ulteriore_detrazione"),
        ("fringe_benefit", "fringe_benefit"),
        ("bonus_pdr", "pdr"),
        ("travel_allowance", "travel_allowance"),
        ("rinnovo_substitute_tax", "rinnovo"),
        ("notte_festivi_turni_substitute_tax", "notte_festivi_turni"),
    ],
)
def test_tax_capability_names_its_rule(capability: str, location: str) -> None:
    """Each capability reports its corresponding source location."""
    ctx = _context()
    name, _ = tax_rules(ctx)[capability][0]
    assert name.endswith(f":{location}")


def test_somma_uses_its_own_ruleset_and_provenance() -> None:
    """The exempt sum is attributed to its own block, not the tax file."""
    ctx = _context()
    somma = ctx.contract.year_rules.somma_esente
    assert somma is not None
    assert somma.ruleset is not None
    assert tax_rules(ctx)["somma_esente"] == (
        (f"{somma.ruleset.id}:somma_esente", somma.provenance),
    )


def test_termination_tfr_includes_tax_brackets() -> None:
    """Termination TFR reports the brackets used for taxation."""
    ctx = _context()
    rules = ctx.contract.year_rules
    assert rules.ruleset is not None
    assert (
        f"{rules.ruleset.id}:irpef_brackets",
        rules.irpef_brackets_provenance,
    ) in tax_rules(ctx)["termination_tfr"]


def test_apprentice_reports_apprentice_provenance() -> None:
    """The employee's rates come from the apprentice block."""
    ctx = _context(
        contract_type=Apprentice(months_elapsed=3, track="professionalizzante_36")
    )
    rules = ctx.contract.year_rules
    assert rules.inps_ruleset is not None
    assert rules.apprentice is not None
    assert contract_rules(ctx)["inps_employee"][0] == (
        f"{rules.inps_ruleset.id}:apprentice",
        rules.apprentice.provenance,
    )


def test_fixed_term_reports_additional_rate_only_for_fixed_term() -> None:
    """Only a fixed-term contract reports the additional contribution."""
    fixed = _context(contract_type=FixedTerm())
    permanent = _context(contract_type=Permanent())
    rules = fixed.contract.year_rules
    assert rules.ruleset is not None
    item = (
        f"{rules.ruleset.id}:fixed_term_additional_rate",
        rules.fixed_term_additional_rate_provenance,
    )
    assert item in contract_rules(fixed)["inps_employer"]
    assert item not in contract_rules(permanent)["inps_employer"]


def test_public_tfr_reports_public_rate() -> None:
    """The public INPS regime uses its public rate when available."""
    ctx = _context()
    rules = ctx.contract.year_rules
    assert rules.ruleset is not None
    tfr = rules.tfr.model_copy(update={"public_rate": Decimal("0.0691")})
    year = rules.model_copy(update={"tfr": tfr})
    ctx = replace(
        ctx,
        contract=replace(ctx.contract, year_rules=year),
        request=replace(ctx.request, public_end_of_service=PublicEndOfService.TFR_INPS),
    )
    assert tax_rules(ctx)["tfr"] == (
        (f"{rules.ruleset.id}:tfr.public_rate", tfr.public_rate_provenance),
    )


def test_private_tfr_reports_accrual_even_with_public_rate() -> None:
    """A public rate does not replace the ordinary private accrual rule."""
    ctx = _context()
    rules = ctx.contract.year_rules
    assert rules.ruleset is not None
    tfr = rules.tfr.model_copy(update={"public_rate": Decimal("0.0691")})
    year = rules.model_copy(update={"tfr": tfr})
    ctx = replace(ctx, contract=replace(ctx.contract, year_rules=year))
    assert tax_rules(ctx)["tfr"][0] == (f"{rules.ruleset.id}:tfr", tfr.provenance)


def test_termination_tfr_reports_settlement_rules() -> None:
    """Termination includes the separate taxation settlement source."""
    ctx = _context()
    settlement = ctx.contract.year_rules.tfr_settlement
    assert settlement is not None
    name = (
        settlement.ruleset.id
        if settlement.ruleset is not None
        else f"tax/{settlement.year}/tfr-settlement"
    )
    assert (f"{name}:separate_taxation", settlement.separate_taxation.provenance) in (
        tax_rules(ctx)["termination_tfr"]
    )


def test_regional_surtax_uses_region_table() -> None:
    """Emilia-Romagna resolves to its regional table entry."""
    ctx = _context(regione="IT-45")
    surtax = ctx.repo.load_surtax_rules(2026)
    assert surtax is not None
    assert surtax.regional_ruleset is not None
    entry = surtax.regionale["Emilia-Romagna"]
    assert _surtax_rules(ctx, regional=True) == (
        (
            f"{surtax.regional_ruleset.id}:rates[Emilia-Romagna]",
            entry.provenance or surtax.regional_provenance,
        ),
    )


class _NoSurtax(BundledKnowledgeRepository):
    def load_surtax_rules(self, year: int) -> None:  # type: ignore[override]
        return None


@pytest.mark.parametrize("regional", [True, False])
def test_a_repository_without_surtax_tables_reports_no_surtax_rule(
    regional: bool,
) -> None:
    """``load_surtax_rules`` may return ``None``: there is no table to name."""
    ctx = replace(_context(regione="IT-45"), repo=_NoSurtax())

    assert _surtax_rules(ctx, regional=regional) == ()
