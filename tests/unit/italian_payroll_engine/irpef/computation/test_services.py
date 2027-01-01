"""compute_tax: IRPEF breakdown of one period from in-memory year rules."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from italian_payroll_engine.irpef.computation.services import compute_tax
from italian_payroll_engine.irpef.models import SterilizzazioneDetrazioniRules
from italian_payroll_engine.tax_credit.account.models import UlterioreDetrazioneAccount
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
from tests.unit.italian_payroll_engine.builders import make_year_rules
from tests.unit.italian_payroll_engine.irpef.builders import (
    ANNUAL_TAX_FACTS,
    OPENING_TAX_CREDITS,
    ORDINARY_TAX_RUN,
    tax_withholding,
)

_ZERO = Decimal(0)


class TestResolveTaxComputation:
    """compute_tax: IRPEF breakdown with rule_id and fonte annotation."""

    def test_ordinary_tax_positive_for_typical_income(self) -> None:
        """Typical income produces positive ordinary_tax and irpef_gross component."""
        rules = make_year_rules()
        tc = compute_tax(
            Decimal(25000),
            rules,
            facts=ANNUAL_TAX_FACTS,
            withholding=tax_withholding(
                12,
                opening_irpef_withheld=_ZERO,
                period=PayPeriod(
                    regular_taxable=Decimal("2083.33"), day_share=Decimal(31) / 365
                ),
            ),
            credit_state=OPENING_TAX_CREDITS,
            run=ORDINARY_TAX_RUN,
        ).computation
        assert tc.ordinary_tax > _ZERO
        names = [c.name for c in tc.components]
        assert "irpef_gross" in names
        assert "work_deduction" in names

    def test_a_run_without_pay_withholds_nothing_before_the_conguaglio(self) -> None:
        """Art. 23 c. 2 DPR 600/1973 withholds on the pay of the period."""
        tc = compute_tax(
            Decimal(25000),
            make_year_rules(),
            facts=ANNUAL_TAX_FACTS,
            withholding=tax_withholding(12),
            credit_state=OPENING_TAX_CREDITS,
            run=ORDINARY_TAX_RUN,
        )
        assert tc.computation.ordinary_tax == _ZERO

    def test_trattamento_integrativo_emitted_when_eligible(self) -> None:
        """Low-income worker with positive irpef: trattamento component emitted."""
        rules = make_year_rules()
        ti = TrattamentoIntegrativoRules(
            threshold_mid=Decimal(15000),
            threshold_upper=Decimal(28000),
            max_amount=Decimal(1200),
        )
        rules_with_ti = rules.model_copy(update={"trattamento_integrativo": ti})
        tc = compute_tax(
            Decimal(10000),
            rules_with_ti,
            facts=ANNUAL_TAX_FACTS,
            withholding=tax_withholding(12, opening_irpef_withheld=_ZERO),
            credit_state=OPENING_TAX_CREDITS,
            run=ORDINARY_TAX_RUN,
        ).computation
        names = [c.name for c in tc.components]
        assert "trattamento_integrativo" in names
        assert tc.trattamento_integrativo > _ZERO

    def test_no_trattamento_when_rules_absent(self) -> None:
        """When trattamento_integrativo rules are absent the period credit is zero."""
        rules = make_year_rules()
        # Default make_year_rules() has trattamento_integrativo=None
        tc = compute_tax(
            Decimal(10000),
            rules,
            facts=ANNUAL_TAX_FACTS,
            withholding=tax_withholding(12, opening_irpef_withheld=_ZERO),
            credit_state=OPENING_TAX_CREDITS,
            run=ORDINARY_TAX_RUN,
        ).computation
        names = [c.name for c in tc.components]
        assert "trattamento_integrativo" not in names
        assert tc.trattamento_integrativo == _ZERO

    def test_ulteriore_detrazione_zero_not_emitted(self) -> None:
        """ulteriore_detrazione configured but income outside range: not emitted."""
        rules = make_year_rules()
        ud_rules = UlterioreDetrazioneRules(
            threshold_low=Decimal(20000),
            threshold_mid=Decimal(32000),
            threshold_high=Decimal(40000),
            max_amount=Decimal(720),
        )
        rules_with_ud = rules.model_copy(update={"ulteriore_detrazione": ud_rules})
        # taxable=10000 <= threshold_low → zero
        tc = compute_tax(
            Decimal(10000),
            rules_with_ud,
            facts=ANNUAL_TAX_FACTS,
            withholding=tax_withholding(12),
            credit_state=OPENING_TAX_CREDITS,
            run=ORDINARY_TAX_RUN,
        ).computation
        names = [c.name for c in tc.components]
        assert "ulteriore_detrazione" not in names

    def test_art_16ter_reduction_leaves_family_deductions_whole(self) -> None:
        """Above 200,000 EUR the trace keeps the art. 12 deductions in full.

        Art. 16-ter c. 5-bis TUIR (L. 199/2025 art. 1 c. 4) lowers only the
        19% oneri, party donations and catastrophe premiums, none of them
        computed here: no reduction line, family deductions 1,000.
        """
        rules = make_year_rules()
        steriliz = SterilizzazioneDetrazioniRules(
            threshold=Decimal(200000), reduction=Decimal(440)
        )
        rules_with_s = rules.model_copy(update={"sterilizzazione_detrazioni": steriliz})
        tc = compute_tax(
            Decimal(250000),
            rules_with_s,
            facts=replace(ANNUAL_TAX_FACTS, family_deductions=Decimal(1000)),
            withholding=tax_withholding(12),
            credit_state=OPENING_TAX_CREDITS,
            run=ORDINARY_TAX_RUN,
        ).computation
        amounts = {c.name: c.amount for c in tc.components}
        assert "sterilizzazione_detrazioni" not in amounts
        assert amounts["family_deductions"] == Decimal(1000)

    def test_somma_esente_emitted_for_low_income(self) -> None:
        """somma_esente: low-income worker receives positive bonus component."""
        rules = make_year_rules()
        se_rules = SommaEsenteRules(
            bands=[SommaEsenteBand(up_to=Decimal(20000), rate=Decimal("0.07"))]
        )
        rules_with_se = rules.model_copy(update={"somma_esente": se_rules})
        tc = compute_tax(
            Decimal(10000),
            rules_with_se,
            facts=ANNUAL_TAX_FACTS,
            withholding=tax_withholding(12),
            credit_state=OPENING_TAX_CREDITS,
            run=ORDINARY_TAX_RUN,
        ).computation
        names = [c.name for c in tc.components]
        assert "somma_esente" in names


def _minimum_reasons(*, days: int, fixed_term: bool | None = None) -> list[str]:
    if fixed_term is None:
        result = compute_tax(
            Decimal(6000),
            make_year_rules(),
            facts=replace(ANNUAL_TAX_FACTS, eligible_work_days=days),
            withholding=tax_withholding(1),
            credit_state=OPENING_TAX_CREDITS,
            run=ORDINARY_TAX_RUN,
        )
    else:
        result = compute_tax(
            Decimal(6000),
            make_year_rules(),
            facts=replace(
                ANNUAL_TAX_FACTS, eligible_work_days=days, fixed_term=fixed_term
            ),
            withholding=tax_withholding(1),
            credit_state=OPENING_TAX_CREDITS,
            run=ORDINARY_TAX_RUN,
        )
    return [
        d.reason_code
        for d in result.decisions
        if d.reason_code == "minimum_proportioned_to_days"
    ]


def test_a_minimum_left_to_the_tax_return_is_traced() -> None:
    """100 days of 6,000 EUR: the whole minimum exceeds the proportioned one."""
    assert _minimum_reasons(days=100) == ["minimum_proportioned_to_days"]


def test_the_fixed_term_minimum_reaches_the_minimum_decision() -> None:
    """At 200 days only a fixed-term employment leaves a minimum to the return.

    The worker is open-ended unless the run says otherwise.
    """
    assert _minimum_reasons(days=200, fixed_term=True) == [
        "minimum_proportioned_to_days"
    ]
    assert _minimum_reasons(days=200, fixed_term=False) == []
    assert _minimum_reasons(days=200) == []


def test_the_withholding_due_is_the_net_irpef_less_what_was_withheld() -> None:
    """Positive while still owed: the annual net less the opening withholding."""
    result = compute_tax(
        Decimal(25000),
        make_year_rules(),
        facts=ANNUAL_TAX_FACTS,
        withholding=tax_withholding(1, opening_irpef_withheld=Decimal(500)),
        credit_state=OPENING_TAX_CREDITS,
        run=ORDINARY_TAX_RUN,
    )

    assert result.irpef_net > Decimal(500)
    assert result.computation.withholding_due == result.irpef_net - Decimal(500)


def test_fixed_term_deduction_uses_the_configured_floor() -> None:
    """With a synthetic €2,000 fixed-term floor, €2,300 gross leaves €300 tax."""
    rules = make_year_rules()
    work = rules.work_deduction
    floor = work.minimum.model_copy(update={"fixed_term": Decimal(2000)})
    rules = rules.model_copy(
        update={"work_deduction": work.model_copy(update={"minimum": floor})}
    )
    result = compute_tax(
        Decimal(10000),
        rules,
        facts=replace(ANNUAL_TAX_FACTS, fixed_term=True),
        withholding=tax_withholding(1),
        credit_state=OPENING_TAX_CREDITS,
        run=ORDINARY_TAX_RUN,
    )
    assert result.irpef_net == Decimal(300)


def test_tax_computation_advances_both_credit_recovery_plans() -> None:
    """The adjustment takes €20 of the €180 deduction balance and €10 of the bonus."""
    rules = make_year_rules().model_copy(
        update={
            "ulteriore_detrazione": UlterioreDetrazioneRules(
                threshold_low=Decimal(20000),
                threshold_mid=Decimal(32000),
                threshold_high=Decimal(40000),
                max_amount=Decimal(720),
            ),
            "trattamento_integrativo": TrattamentoIntegrativoRules(
                threshold_mid=Decimal(15000),
                threshold_upper=Decimal(28000),
                max_amount=Decimal(1200),
            ),
        }
    )
    result = compute_tax(
        Decimal(45000),
        rules,
        facts=ANNUAL_TAX_FACTS,
        withholding=tax_withholding(1),
        credit_state=replace(
            OPENING_TAX_CREDITS,
            opening_tratt_ytd=Decimal(70),
            ulteriore_account=UlterioreDetrazioneAccount(recognized=Decimal(200)),
            ulteriore_plan=RecoveryPlan(
                "ulteriore_detrazione_lavoro", Decimal(200), Decimal(20), 10, 1
            ),
            recovery_plan=RecoveryPlan(
                "trattamento_integrativo", Decimal(80), Decimal(10), 8, 1
            ),
        ),
        run=InstallmentRun(adjustment=True),
    )
    annual = next(
        d for d in result.decisions if d.capability == "ulteriore_detrazione_lavoro"
    )
    assert annual.inputs["taxable_income"] == Decimal(45000)
    assert result.ulteriore is not None
    assert result.ulteriore.deferred == Decimal(160)
    assert result.ulteriore.installment is not None
    assert result.ulteriore.installment.amount == Decimal(20)
    assert result.computation.trattamento_integrativo == Decimal(-10)
    assert result.recovery_plan is not None
    assert result.recovery_plan.residual == Decimal(60)


class TestStatedOtherIncome:
    """Every credit reads the same reddito complessivo once it is stated."""

    @staticmethod
    def _annual(external: Decimal) -> dict[str, Decimal]:
        ti = TrattamentoIntegrativoRules(
            threshold_mid=Decimal(15000),
            threshold_upper=Decimal(28000),
            max_amount=Decimal(1200),
        )
        rules = make_year_rules().model_copy(update={"trattamento_integrativo": ti})
        components = compute_tax(
            Decimal(14000),
            rules,
            facts=replace(ANNUAL_TAX_FACTS, external_income=external),
            withholding=tax_withholding(1),
            credit_state=OPENING_TAX_CREDITS,
            run=ORDINARY_TAX_RUN,
        ).computation.components
        return {c.name: c.amount for c in components}

    def test_other_income_above_the_upper_threshold_removes_the_trattamento(
        self,
    ) -> None:
        """14,000 here plus 20,000 elsewhere is 34,000: above 28,000 (D.L. 3/2020).

        Without other income the 14,000 alone earns the full 1,200.
        """
        assert self._annual(_ZERO)["trattamento_integrativo"] == Decimal(1200)
        assert "trattamento_integrativo" not in self._annual(Decimal(20000))

    def test_other_income_lowers_the_art_13_deduction(self) -> None:
        """Art. 13 TUIR measures the deduction on the reddito complessivo."""
        alone = self._annual(_ZERO)["work_deduction"]
        assert self._annual(Decimal(20000))["work_deduction"] < alone
