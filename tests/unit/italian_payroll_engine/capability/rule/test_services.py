"""Rule identifiers and records reported for a real payroll context."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.capability.rule.services import (
    LOADED,
    _family_rules,
    _in_force,
    _pension_rules,
    _standby_rules,
    _surtax_rules,
    contract_rules,
    tax_rules,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import (
    PublicEndOfService,
    WeeklyHours,
)
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.pension_fund.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.family.models import FamilyDeductionRules
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.surtax.models import SurtaxRules


def _context(
    *,
    ccnl_id: str = "metalmeccanico-federmeccanica",
    level_code: str = "C3",
    **kwargs: object,
) -> RunContext:
    """Build a real March payroll context from bundled rules.

    Returns:
        The normalized payroll context.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id=ccnl_id,
        level_code=level_code,
        **kwargs,  # type: ignore[arg-type]
    )
    return build_context(request, bundled_repository(), bundled_policies())


def _named_ccnl(ctx: RunContext, name: str) -> RunContext:
    """Use an explicit ruleset ID distinct from the agreement slug fallback.

    Returns:
        The run context with the named agreement ruleset.
    """
    ccnl = ctx.contract.ccnl
    assert ccnl.ruleset is not None
    ruleset = ccnl.ruleset.model_copy(update={"id": name})
    return replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"ruleset": ruleset})
        ),
    )


class _RuleTables(BundledKnowledgeRepository):
    def __init__(
        self,
        *,
        family: FamilyDeductionRules | None = None,
        surtax: SurtaxRules | None = None,
    ) -> None:
        self._family = family
        self._surtax = surtax

    def load_family_deduction_rules(self, year: int) -> FamilyDeductionRules:
        return self._family or super().load_family_deduction_rules(year)

    def load_surtax_rules(self, year: int) -> SurtaxRules:
        return self._surtax or super().load_surtax_rules(year)


@pytest.mark.parametrize("name", [None, "ccnl/metalmeccanica/renewal"])
def test_salary_reports_active_extra_month_period(name: str | None) -> None:
    """The active additional-month period is included in salary rules."""
    ctx = _context()
    if name is not None:
        ctx = _named_ccnl(ctx, name)
    ccnl = ctx.contract.ccnl
    assert ccnl.ruleset is not None
    period = ccnl.parameters.additional_months.period_at(ctx.contract.tctx.competence)
    assert period is not None
    assert (
        f"{ccnl.ruleset.id}:additional_months[{period.valid_from}]",
        period.provenance,
    ) in contract_rules(ctx)["base_salary"]


@pytest.mark.parametrize("allowance", [False, True], ids=["tranche", "allowance"])
def test_salary_uses_the_pay_element_record_before_the_level_record(
    *,
    allowance: bool,
) -> None:
    """The active tranche and cash-handling allowance cite their own clauses."""
    ctx = _context(roles=frozenset({"maneggio_denaro"}))
    ccnl, level = ctx.contract.ccnl, ctx.contract.level
    assert ccnl.ruleset is not None
    if allowance:
        record = next(
            a for a in level.fixed_allowances if a.code == "MANEGGIO_DENARO"
        ).provenance
        location = "fixed_allowances[MANEGGIO_DENARO]"
    else:
        record = next(
            p for p in level.base_salary.periods if p.valid_from == date(2025, 6, 1)
        ).provenance
        location = "base_salary[2025-06-01]"
    assert record is not None
    assert record != level.provenance
    assert (f"{ccnl.ruleset.id}:levels[C3].{location}", record) in (
        contract_rules(ctx)["base_salary"]
    )


@pytest.mark.parametrize("name", [None, "tax/2026/family/supplement"])
def test_family_reports_ruleset_identity(name: str | None) -> None:
    """Family deductions report the identity of their own ruleset."""
    ctx = _context()
    rules = ctx.repo.load_family_deduction_rules(ctx.fiscal_year)
    assert rules.ruleset is not None
    if name is not None:
        rules = rules.model_copy(
            update={"ruleset": rules.ruleset.model_copy(update={"id": name})}
        )
        ctx = replace(ctx, repo=_RuleTables(family=rules))
    assert rules.ruleset is not None
    assert _family_rules(ctx)[0] == (
        f"{rules.ruleset.id}:spouse",
        rules.spouse.provenance,
    )


@pytest.mark.parametrize("name", [None, "ccnl/metalmeccanica/renewal"])
def test_standby_reports_record(name: str | None) -> None:
    """Standby reports the CCNL standby block and its source."""
    ctx = _context()
    if name is not None:
        ctx = _named_ccnl(ctx, name)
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


@pytest.mark.parametrize("name", [None, "ccnl/metalmeccanica/renewal"])
def test_pension_reports_enrolled_fund_period(name: str | None) -> None:
    """The enrolled fund's active rate periods are attributed to that fund."""
    ctx = _context(pension_fund=PensionFundEnrolment("COMETA", Decimal("0.012"), True))
    if name is not None:
        ctx = _named_ccnl(ctx, name)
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


def test_pension_reports_the_contractual_prevedi_period_without_enrolment() -> None:
    """Level 3 of Edilizia ANCE still reads its mandatory contribution clause."""
    name = "ccnl/edilizia/impiegati/renewal"
    ctx = _named_ccnl(
        _context(
            ccnl_id="edilizia-ance-impiegati",
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(date(2026, 3, 1)),
            paid_into_fund_before=True,
            pension_fund=NoPensionFund(),
        ),
        name,
    )
    spec = ctx.contract.ccnl.parameters.contractual_fund_contribution
    assert spec is not None
    assert (
        f"{name}:contractual_fund_contribution[3][2019-10-01]",
        spec.provenance,
    ) in (_pension_rules(ctx))


@pytest.mark.parametrize(
    "enrolment", [None, NoPensionFund()], ids=["unstated", "declined"]
)
def test_pension_reports_only_the_statutory_rule_without_enrolment(
    enrolment: NoPensionFund | None,
) -> None:
    """Neither an absent nor a declined enrolment selects a fund rate."""
    ctx = _context(pension_fund=enrolment)
    ccnl, tax = ctx.contract.ccnl, ctx.contract.year_rules
    assert tax.ruleset is not None
    assert tax.complementary_pension is not None
    assert tax.complementary_pension.provenance is not None
    # An absent selection must not collide with a configured fund code.
    fund = ccnl.parameters.employer_funds[0].model_copy(update={"code": "XXXX"})
    params = ccnl.parameters.model_copy(
        update={"employer_funds": (*ccnl.parameters.employer_funds, fund)}
    )
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"parameters": params})
        ),
    )
    assert _pension_rules(ctx) == (
        (
            f"{tax.ruleset.id}:complementary_pension",
            tax.complementary_pension.provenance,
        ),
    )


def test_contractual_funds_key_is_present() -> None:
    """Contractual health fund rules have a stable capability key."""
    assert "contractual_funds" in contract_rules(_context())


def test_seniority_uses_the_explicit_ccnl_identity() -> None:
    """The seniority clause belongs to the actual ruleset, not the agreement slug."""
    name = "ccnl/metalmeccanica/renewal"
    ctx = _named_ccnl(_context(), name)
    assert contract_rules(ctx)["seniority"] == (
        (
            f"{name}:seniority_increments",
            ctx.contract.ccnl.parameters.seniority_increments.provenance,
        ),
    )


@pytest.mark.parametrize("capability", ["inps_employee", "assistance_contribution"])
def test_domestic_contributions_keep_their_own_sources(capability: str) -> None:
    """The statutory flat rates and the assistance charge keep separate sources."""
    ctx = _context(
        ccnl_id="lavoro-domestico-non-convivente",
        level_code="B",
        weekly_hours=WeeklyHours(Decimal(40)),
    )
    year, ccnl = ctx.contract.year_rules, ctx.contract.ccnl
    if capability == "inps_employee":
        assert year.inps_ruleset is not None
        assert year.domestic_contributions is not None
        assert year.domestic_contributions.provenance is not None
        expected = (
            f"{year.inps_ruleset.id}:domestic_contributions",
            year.domestic_contributions.provenance,
        )
    else:
        assert ccnl.ruleset is not None
        assistance = ccnl.parameters.assistance_contribution
        assert assistance is not None
        expected = (
            f"{ccnl.ruleset.id}:parameters.assistance_contribution",
            assistance.provenance,
        )
    assert expected in contract_rules(ctx)[capability]


def test_insured_group_uses_the_inps_ruleset() -> None:
    """An A1 porter reads the INPS table for the fabbricati_portieri group."""
    ctx = _context(ccnl_id="portieri-fabbricati-confedilizia", level_code="A1")
    year = ctx.contract.year_rules
    assert year.inps_ruleset is not None
    assert year.inps is not None
    assert year.inps.insured_group is not None
    assert (
        f"{year.inps_ruleset.id}:inps.insured_groups[fabbricati_portieri]",
        year.inps.insured_group.provenance,
    ) in contract_rules(ctx)["inps_employee"]


def test_sick_pay_supplement_uses_the_inps_ruleset() -> None:
    """The pubblici esercizi regime adds its sickness supplement to employer INPS."""
    ctx = _context(ccnl_id="pubblici-esercizi-fipe-angem", level_code="4")
    year = ctx.contract.year_rules
    assert year.inps_ruleset is not None
    assert year.inps is not None
    supplement = year.inps.sick_pay_supplements["pubblici_esercizi"]
    assert (
        f"{year.inps_ruleset.id}:inps.sick_pay_supplements[pubblici_esercizi]",
        supplement.provenance,
    ) in contract_rules(ctx)["inps_employer"]


@pytest.mark.parametrize(
    ("capability", "location"),
    [
        ("inps_employer", "minimum_base"),
        ("inps_employee", "employee_additional"),
        ("ivs_ceiling_eligibility", "ceiling"),
    ],
)
def test_standard_inps_names_each_contribution_rule_and_its_record(
    capability: str,
    location: str,
) -> None:
    """The minimum, additional employee IVS and ceiling have distinct sources."""
    ctx = _context()
    year = ctx.contract.year_rules
    assert year.inps_ruleset is not None
    assert year.inps is not None
    if location == "ceiling":
        record = year.inps.ceiling_record
    else:
        block = (
            year.inps.minimum_base
            if location == "minimum_base"
            else year.inps.employee_additional
        )
        assert block is not None
        record = block.provenance
    assert record is not None
    assert (f"{year.inps_ruleset.id}:inps.{location}", record) in contract_rules(ctx)[
        capability
    ]


@pytest.mark.parametrize("entry_record", [False, True], ids=["table", "entry"])
def test_municipal_surtax_reports_the_belfiore_entry_not_the_region(
    *,
    entry_record: bool,
) -> None:
    """The municipal tax of Modena reads F257 and its own municipal source."""
    ctx = _context(regione="IT-45", comune_belfiore="F257")
    rules = ctx.repo.load_surtax_rules(2026)
    assert rules is not None
    assert rules.municipal_ruleset is not None
    modena = rules.comunale["F257"]
    if entry_record:
        record = RuleProvenance(status=ProvenanceStatus.ASSUMED, note="Modena entry")
        assert record != rules.municipal_provenance
        modena = modena.model_copy(update={"provenance": record})
        rules = rules.model_copy(
            update={
                "municipal_ruleset": rules.municipal_ruleset.model_copy(
                    update={"id": "surtax/2026/municipal/revision"}
                ),
                "comunale": {**rules.comunale, "F257": modena},
            }
        )
        ctx = replace(ctx, repo=_RuleTables(surtax=rules))
    assert rules.municipal_ruleset is not None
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
    rules, var = ctx.contract.year_rules, ctx.var_pay_rules
    assert rules.ruleset is not None
    assert var.ruleset is not None
    var_name = "tax/variable-pay-rules/2026/revision"
    ctx = replace(
        ctx,
        var_pay_rules=var.model_copy(
            update={
                "ruleset": var.ruleset.model_copy(update={"id": var_name}),
            }
        ),
    )
    name, record = tax_rules(ctx)[capability][0]
    assert name.endswith(f":{location}")
    if location in {"trattamento_integrativo", "ulteriore_detrazione"}:
        credit = getattr(rules, location)
        assert credit is not None
        assert credit.provenance is not None
        assert (name, record) == (f"{rules.ruleset.id}:{location}", credit.provenance)
    else:
        assert name == f"{var_name}:{location}"


def test_tfr_revaluation_reports_rate_index_and_substitute_tax() -> None:
    """The revaluation capability reads the three rules of the revaluation file."""
    ctx = _context()
    block = ctx.contract.year_rules.tfr_revaluation
    assert block is not None
    assert block.ruleset is not None
    name = block.ruleset.id
    assert tax_rules(ctx)["tfr_revaluation"] == (
        (f"{name}:rate", block.rate.provenance),
        (f"{name}:price_index", block.price_index.provenance),
        (f"{name}:substitute_tax", block.substitute_tax.provenance),
    )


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
    assert (f"{rules.ruleset.id}:tfr", rules.tfr.provenance) in (
        tax_rules(ctx)["termination_tfr"]
    )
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


@pytest.mark.parametrize(
    "without_work", [True, False], ids=["no-work-rules", "no-standby"]
)
def test_standby_without_a_clause_has_no_record(*, without_work: bool) -> None:
    """A missing work or standby block cannot supply a source record."""
    ctx = _context()
    ccnl = ctx.contract.ccnl
    assert ccnl.ruleset is not None
    assert ccnl.work_rules is not None
    work = (
        None
        if without_work
        else ccnl.work_rules.model_copy(update={"standby_rules": None})
    )
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"work_rules": work})
        ),
    )
    assert _standby_rules(ctx) == (
        (f"{ccnl.ruleset.id}:work_rules.standby_rules", None),
    )


@pytest.mark.parametrize(
    ("capability", "expected"),
    [
        (
            "base_salary",
            "ccnl/metalmeccanico-federmeccanica:levels[C3].base_salary[2025-06-01]",
        ),
        ("seniority", "ccnl/metalmeccanico-federmeccanica:seniority_increments"),
        ("standby", "ccnl/metalmeccanico-federmeccanica:work_rules.standby_rules"),
        (
            "pension_fund_contribution",
            "ccnl/metalmeccanico-federmeccanica:employer_funds[COMETA].rate[2017-06-01]",
        ),
        ("pension_fund_contribution", "tax/2026:complementary_pension"),
        ("family_deductions", "tax/2026/family-deductions:spouse"),
        ("addizionale_regionale", "surtax/2026/regionale:rates[]"),
        ("addizionale_comunale", "surtax/2026/comunale:rates[]"),
        ("inps_employee", "inps/2026:inps"),
        ("inps_employer", "tax/2026:fixed_term_additional_rate"),
        ("irpef", "tax/2026:irpef_brackets"),
        ("somma_esente", "tax/2026/somma:somma_esente"),
        ("fringe_benefit", "tax/variable-pay-rules/2026:fringe_benefit"),
        ("tfr_revaluation", "tax/2026/tfr-revaluation:rate"),
    ],
)
def test_rules_without_identity_use_their_default_namespace(
    capability: str,
    expected: str,
) -> None:
    """An unversioned file is named for its agreement, branch or applicable year."""
    ctx = _context(
        contract_type=FixedTerm(),
        pension_fund=PensionFundEnrolment("COMETA", Decimal("0.012"), True),
    )
    year, ccnl = ctx.contract.year_rules, ctx.contract.ccnl
    assert year.tfr_revaluation is not None
    year = year.model_copy(
        update={
            "ruleset": None,
            "inps_ruleset": None,
            "somma_esente": None,
            "tfr_revaluation": year.tfr_revaluation.model_copy(
                update={"ruleset": None}
            ),
        }
    )
    family = ctx.repo.load_family_deduction_rules(2026)
    surtax = ctx.repo.load_surtax_rules(2026)
    assert surtax is not None
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract,
            ccnl=ccnl.model_copy(update={"ruleset": None}),
            year_rules=year,
        ),
        var_pay_rules=ctx.var_pay_rules.model_copy(update={"ruleset": None}),
        repo=_RuleTables(
            family=family.model_copy(update={"ruleset": None}),
            surtax=surtax.model_copy(
                update={"regional_ruleset": None, "municipal_ruleset": None}
            ),
        ),
    )
    if capability in LOADED:
        rules = LOADED[capability](ctx)
    else:
        rules = (contract_rules(ctx) | tax_rules(ctx))[capability]
    assert expected in {name for name, _ in rules}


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
