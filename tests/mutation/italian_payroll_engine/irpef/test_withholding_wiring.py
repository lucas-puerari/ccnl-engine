"""The annual and period tax inputs remain connected to the payroll run."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.family.inputs import (
    DependentRelationship,
    FamilyComposition,
)
from italian_payroll_engine.family.loaders import load_family_deduction_rules
from italian_payroll_engine.irpef.computation.services import compute_tax
from italian_payroll_engine.irpef.other_income.inputs import (
    CurrentYearTaxFacts,
    IncomeEstimateQuality,
)
from italian_payroll_engine.irpef.position.models import FiscalPosition
from italian_payroll_engine.irpef.prior.rules import PriorTotals
from italian_payroll_engine.irpef.services import (
    ULTERIORE_INCOME_UNKNOWN,
    ulteriore_issues,
    withhold_irpef,
)
from italian_payroll_engine.tax_credit.account.models import UlterioreDetrazioneAccount
from italian_payroll_engine.tax_credit.art15.inputs import Art15Expense, Art15Kind
from italian_payroll_engine.tax_credit.foreign.inputs import ForeignTaxPaid
from italian_payroll_engine.tax_credit.models import (
    SommaEsenteBand,
    SommaEsenteRules,
    TrattamentoIntegrativoRules,
    UlterioreDetrazioneRules,
)
from italian_payroll_engine.tax_credit.recovery.models import (
    InstallmentRun,
    RecoveryPlan,
)
from italian_payroll_engine.withholding.rules import PayPeriod
from tests.integration.italian_payroll_engine.family.builders import declared_dependent
from tests.unit.italian_payroll_engine.builders import make_year_rules
from tests.unit.italian_payroll_engine.irpef.builders import (
    ANNUAL_TAX_FACTS,
    OPENING_TAX_CREDITS,
    ORDINARY_TAX_RUN,
    tax_withholding,
)

_D = Decimal
_RULES = make_year_rules().model_copy(
    update={
        "ulteriore_detrazione": UlterioreDetrazioneRules(
            threshold_low=_D(20000),
            threshold_mid=_D(32000),
            threshold_high=_D(40000),
            max_amount=_D(720),
        ),
        "somma_esente": SommaEsenteRules(
            bands=[SommaEsenteBand(up_to=_D(20000), rate=_D("0.07"))]
        ),
    }
)


def _input(**changes: object) -> Any:  # noqa: ANN401
    """Build a regular 2026 run without employment income outside the payroll.

    Returns:
        A run with the specified overrides.
    """
    fields: dict[str, object] = {
        "position": FiscalPosition(),
        "family_deduction_rules": None,
        "rules": _RULES,
        "prior": PriorTotals(),
        "opening": TaxCashState(),
        "withholding": SimpleNamespace(remaining=1),
        "recovery_plan": None,
        "eligible_work_days": 365,
        "period_days": 0,
        "run_month": 12,
        "conguaglio": True,
        "deferred_irpef": _D(0),
        "installment_run": InstallmentRun(),
        "ulteriore_plan": None,
        "foreign_taxes": (),
        "fixed_term_in_year": False,
        "substitute_pay": _D(0),
        "upcoming_substitute": _D(0),
    }
    fields.update(changes)
    return cast("Any", SimpleNamespace(**fields))


def _taxable(annual: str, period: str = "0", separate: str = "0") -> Any:  # noqa: ANN401
    """Supply the annual and period bases independently of social contributions.

    Returns:
        Taxable income with the stated bases.
    """
    return cast(
        "Any",
        SimpleNamespace(projected=_D(annual), period=_D(period), separate=_D(separate)),
    )


def test_due_ulteriore_needs_the_income_of_the_tax_year() -> None:
    """L. 207/2024 art. 1 c. 6 pays 720 at 25,000, not at 10,000."""
    for taxable, expected in (("25000", (ULTERIORE_INCOME_UNKNOWN,)), ("10000", ())):
        inp = _input(conguaglio=False)
        result = withhold_irpef(inp, _taxable(taxable), _D(0))
        assert ulteriore_issues(inp, result) == expected
        assert result.family is None
    facts = CurrentYearTaxFacts.employment_only(2026, date(2026, 12, 1))
    inp = _input(position=FiscalPosition(current_year=facts))
    assert ulteriore_issues(inp, withhold_irpef(inp, _taxable("25000"), _D(0))) == ()


def test_zero_ulteriore_does_not_report_missing_income() -> None:
    """L. 207/2024 art. 1 c. 6: zero euro is not a due deduction."""
    irpef = cast(
        "Any",
        SimpleNamespace(
            tax=SimpleNamespace(
                computation=SimpleNamespace(
                    components=(
                        SimpleNamespace(name="ulteriore_detrazione", amount=_D(0)),
                    )
                ),
            )
        ),
    )
    assert ulteriore_issues(_input(), irpef) == ()


def test_period_day_share_and_full_tax_resolution() -> None:
    """Art. 23 c. 2: one day in a one-day employment takes the whole month.

    Of 1,000 EUR period pay, 200 is separate and 800 is regular; with one
    eligible day, the annual work deduction is applied to that one day.
    """
    inp = _input(
        eligible_work_days=1,
        period_days=1,
        conguaglio=False,
        withholding=SimpleNamespace(remaining=12),
    )
    result = withhold_irpef(inp, _taxable("12000", "1000", "200"), _D(0))
    assert result.family is None
    assert result.tax == compute_tax(
        _D(12000),
        _RULES,
        facts=replace(ANNUAL_TAX_FACTS, eligible_work_days=1),
        withholding=tax_withholding(
            12,
            period=PayPeriod(
                regular_taxable=_D(800),
                separate_taxable=_D(200),
                day_share=_D(1),
                family=_D(0),
            ),
        ),
        credit_state=replace(
            OPENING_TAX_CREDITS,
            ulteriore_account=inp.opening.ulteriore_detrazione,
            somma_paid=_D(0),
        ),
        run=ORDINARY_TAX_RUN,
    )


def test_nonclosing_period_does_not_credit_foreign_tax() -> None:
    """Art. 165 TUIR credits 300 EUR foreign tax only at the conguaglio."""
    foreign = (ForeignTaxPaid(country="FR", income=_D(5000), tax=_D(300)),)
    for closing in (False, True):
        inp = _input(foreign_taxes=foreign, conguaglio=closing)
        result = withhold_irpef(inp, _taxable("30000"), _D(0))
        assert result.family is None
        assert result.tax == compute_tax(
            _D(30000),
            _RULES,
            facts=replace(ANNUAL_TAX_FACTS, foreign_taxes=foreign if closing else ()),
            withholding=tax_withholding(1),
            credit_state=replace(
                OPENING_TAX_CREDITS,
                ulteriore_account=inp.opening.ulteriore_detrazione,
                somma_paid=_D(0),
            ),
            run=ORDINARY_TAX_RUN,
        )
        names = {c.name for c in result.tax.computation.components}
        assert ("foreign_tax_credit" in names) == closing


def test_somma_paid_includes_prior_employment() -> None:
    """L. 207/2024 art. 1 cc. 4, 6-7: 18,000 at 7% earns 1,260.

    Of the 720 ulteriore previously recognized, none is due below 20,000;
    the 700 already paid by a prior employer leaves 560 to offset recovery.
    """
    opening = TaxCashState(
        ulteriore_detrazione=UlterioreDetrazioneAccount(recognized=_D(720))
    )
    inp = _input(opening=opening, prior=PriorTotals(somma_esente=_D(700)))
    result = withhold_irpef(inp, _taxable("18000"), _D(0))
    assert result.family is None
    assert result.tax == compute_tax(
        _D(18000),
        _RULES,
        facts=ANNUAL_TAX_FACTS,
        withholding=tax_withholding(1),
        credit_state=replace(
            OPENING_TAX_CREDITS,
            ulteriore_account=opening.ulteriore_detrazione,
            somma_paid=_D(700),
        ),
        run=ORDINARY_TAX_RUN,
    )
    assert result.tax.ulteriore is not None
    assert result.tax.ulteriore.compensated == _D(560)


def test_family_uses_stated_income_and_marks_estimates_at_closing() -> None:
    """Art. 12 TUIR: 25,000 here plus 5,000 elsewhere gives 710 for a spouse.

    At the 2026 conguaglio an estimate, unlike a declaration, remains
    provisional even when the deduction has a numerical value.
    """
    facts = CurrentYearTaxFacts.employment_only(
        2026, date(2026, 12, 1), IncomeEstimateQuality.ESTIMATED
    )
    facts = replace(facts, other_income=_D(5000))
    family = FamilyComposition(
        dependents=(declared_dependent(relationship=DependentRelationship.SPOUSE),)
    )
    inp = _input(
        position=FiscalPosition(family_composition=family, current_year=facts),
        family_deduction_rules=load_family_deduction_rules(2026),
    )
    result = withhold_irpef(inp, _taxable("25000"), _D(0))
    assert result.family is not None
    assert result.family.deductions.total == _D(710)
    assert result.family.decision().reason_code == "estimated_income_at_conguaglio"
    assert result.tax == compute_tax(
        _D(25000),
        _RULES,
        facts=replace(
            ANNUAL_TAX_FACTS, family_deductions=_D(710), external_income=_D(5000)
        ),
        withholding=tax_withholding(1),
        credit_state=replace(
            OPENING_TAX_CREDITS,
            ulteriore_account=inp.opening.ulteriore_detrazione,
            somma_paid=_D(0),
        ),
        run=ORDINARY_TAX_RUN,
    )


def test_art15_uses_the_total_income_at_conguaglio() -> None:
    """Art. 15 c. 3-bis: 500 at 19% times (240,000-140,000)/120,000 is 79.17."""
    facts = CurrentYearTaxFacts.employment_only(2026, date(2026, 12, 1))
    facts = replace(
        facts,
        other_income=_D(10000),
        art15_expenses=(Art15Expense(Art15Kind.LIFE_INSURANCE, _D(500)),),
    )
    inp = _input(position=FiscalPosition(current_year=facts))
    result = withhold_irpef(inp, _taxable("130000"), _D(0))
    assert result.family is None
    assert result.tax == compute_tax(
        _D(130000),
        _RULES,
        facts=replace(ANNUAL_TAX_FACTS, external_income=_D(10000), art15=_D("79.17")),
        withholding=tax_withholding(1),
        credit_state=replace(
            OPENING_TAX_CREDITS,
            ulteriore_account=inp.opening.ulteriore_detrazione,
            somma_paid=_D(0),
        ),
        run=ORDINARY_TAX_RUN,
    )


def test_running_credit_plans_post_their_installments() -> None:
    """D.L. 3/2020 art. 1 c. 3: 80/8 recovers 10 this month.

    L. 207/2024 art. 1 c. 7: an existing 100/10 ulteriore recovery
    also takes 10, or the whole 100 when employment ends in December 2026.
    """
    rules = _RULES.model_copy(
        update={
            "trattamento_integrativo": TrattamentoIntegrativoRules(
                threshold_mid=_D(15000), threshold_upper=_D(28000), max_amount=_D(1200)
            ),
        }
    )
    recovery = RecoveryPlan.create("trattamento_integrativo", _D(80), 8)
    ulteriore = RecoveryPlan.create("ulteriore_detrazione_lavoro", _D(100), 10)
    for final in (False, True):
        run = InstallmentRun(final=final)
        inp = _input(
            rules=rules,
            recovery_plan=recovery,
            ulteriore_plan=ulteriore,
            installment_run=run,
        )
        result = withhold_irpef(inp, _taxable("50000"), _D(0))
        assert result.family is None
        assert result.tax == compute_tax(
            _D(50000),
            rules,
            facts=ANNUAL_TAX_FACTS,
            withholding=tax_withholding(1),
            credit_state=replace(
                OPENING_TAX_CREDITS,
                recovery_plan=recovery,
                ulteriore_account=inp.opening.ulteriore_detrazione,
                ulteriore_plan=ulteriore,
                somma_paid=_D(0),
            ),
            run=run,
        )


def test_deferred_tax_limits_ulteriore_recovery() -> None:
    """Art. 23 c. 3: 1,000 IRPEF deferred cannot fund a 720 recovery.

    At 15,000 the 23% tax is 3,450 and art. 13 deducts 1,955, leaving
    1,495; only 495 remains for deferral after the written request.
    The 1,050 somma (15,000 at 7%) has already been paid.
    """
    opening = TaxCashState(
        ulteriore_detrazione=UlterioreDetrazioneAccount(recognized=_D(720))
    )
    inp = _input(
        opening=opening,
        prior=PriorTotals(somma_esente=_D(1050)),
        deferred_irpef=_D(1000),
    )
    result = withhold_irpef(inp, _taxable("15000"), _D(0))
    assert result.family is None
    assert result.tax == compute_tax(
        _D(15000),
        _RULES,
        facts=ANNUAL_TAX_FACTS,
        withholding=tax_withholding(
            1, opening_irpef_withheld=_D(1000), postponed_irpef=_D(1000)
        ),
        credit_state=replace(
            OPENING_TAX_CREDITS,
            ulteriore_account=opening.ulteriore_detrazione,
            somma_paid=_D(1050),
        ),
        run=ORDINARY_TAX_RUN,
    )
    assert result.tax.ulteriore is not None
    assert result.tax.ulteriore.deferred == _D(495)


def test_no_employment_days_does_not_divide_by_zero() -> None:
    """Art. 13 TUIR gives no deduction for zero eligible days in 2026."""
    inp = _input(eligible_work_days=0, period_days=0, conguaglio=False)
    result = withhold_irpef(inp, _taxable("30000", "1000"), _D(0))
    assert result.family is None
    assert result.tax == compute_tax(
        _D(30000),
        _RULES,
        facts=replace(ANNUAL_TAX_FACTS, eligible_work_days=0),
        withholding=tax_withholding(1, period=PayPeriod(regular_taxable=_D(1000))),
        credit_state=replace(
            OPENING_TAX_CREDITS,
            ulteriore_account=inp.opening.ulteriore_detrazione,
            somma_paid=_D(0),
        ),
        run=ORDINARY_TAX_RUN,
    )
