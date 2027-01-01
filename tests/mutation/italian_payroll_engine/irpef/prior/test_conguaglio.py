"""The conguaglio takes in an earlier employment of the year (art. 23 c. 4).

Chimica D1, hired 1 April 2026, for a worker employed elsewhere from 1
January to 31 March 2026: the CU of that employment certifies 3000.00 of
taxable income and 2000.00 of IRPEF withheld.  The same year without the
request keeps the income in ``other_employment_income``.  Both totals stay
in the first bracket, so the gross tax of the conguaglio grows by
3000.00 x 23% = 690.00; the work deduction counts the 365 days of the two
employments; the IRPEF the other payer withheld counts as withheld.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
    PeriodResult,
)
from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    CurrentYearTaxFacts,
    EmploymentPeriod,
    EmploymentSector,
    FamilyComposition,
    IncomeEstimateQuality,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome
from italian_payroll_engine.ledger.models import AccountKind

_HIRED = date(2026, 4, 1)
_ENGINE = PayrollEngine.bundled()
_PRIOR = PriorEmployerIncome(
    spell=EmploymentSpell(date(2026, 1, 1), date(2026, 3, 31), fixed_term=False),
    taxable=Decimal(3000),
    irpef_withheld=Decimal(2000),
    trattamento_paid=Decimal(0),
    regional_surtax_withheld=Decimal(0),
    municipal_advance_withheld=Decimal(0),
    municipal_surtax_withheld=Decimal(0),
    somma_esente_paid=Decimal(0),
)


def _facts(prior: tuple[PriorEmployerIncome, ...]) -> CurrentYearTaxFacts:
    elsewhere = sum((p.taxable for p in prior), Decimal(0)) or _PRIOR.taxable
    return CurrentYearTaxFacts(
        tax_year=2026,
        other_employment_income=elsewhere,
        other_employment_inps_base=elsewhere,
        other_income=Decimal(0),
        main_dwelling_income=Decimal(0),
        exempt_regime_income=Decimal(0),
        estimated_on=_HIRED,
        quality=IncomeEstimateQuality.DECLARED,
        prior_employers=prior,
    )


def _conguaglio(prior: tuple[PriorEmployerIncome, ...]) -> PeriodResult:
    year = _ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="chimica-farmaceutica-federchimica",
                level_code="D1",
                contract_type=Permanent(),
                category=WorkerCategory.IMPIEGATO,
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                sector=EmploymentSector.PRIVATE,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=True,
            ),
            employer=EmployerProfile(
                headcount=Headcount(60),
                provincial_pay_element=False,
                second_level_premium=True,
            ),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(30000)),
            current_year=_facts(prior),
            default_facts=PeriodFacts(
                regione="IT-25",
                comune_belfiore="F205",
                family_composition=FamilyComposition(),
            ),
        )
    )
    return year.period_results[-1]


def _component(result: PeriodResult, name: str) -> Decimal:
    (item,) = (c for c in result.tax_computation.components if c.name == name)
    return item.amount


def test_the_conguaglio_taxes_the_earlier_income_with_this_one() -> None:
    """Gross tax +690.00, more deduction days, the other withholding counted."""
    taken, kept = _conguaglio((_PRIOR,)), _conguaglio(())

    assert _component(taken, "irpef_gross") - _component(
        kept, "irpef_gross"
    ) == Decimal("690.00")
    assert _component(taken, "work_deduction") > _component(kept, "work_deduction")
    assert taken.tax_computation.withholding_due < kept.tax_computation.withholding_due


def test_the_conguaglio_counts_the_surtax_of_the_earlier_payer() -> None:
    """30.00 of regional surtax stay withheld, 90.00 of municipal come back.

    The income is under the exemption of Milan, so the acconto of 40.00 and
    the saldo of 50.00 the earlier payer withheld are not due.
    """
    prior = replace(
        _PRIOR,
        regional_surtax_withheld=Decimal(30),
        municipal_advance_withheld=Decimal(40),
        municipal_surtax_withheld=Decimal(50),
    )
    result = _conguaglio((prior,))

    assert result.closing_state.cash.tax == replace(
        _conguaglio((_PRIOR,)).closing_state.cash.tax,
        surtax=Decimal(30),
        regional_settled=Decimal(30),
    )
    refunds = [
        entry.amount
        for entry in result.ledger_entries
        if entry.account == AccountKind.SURTAX_REFUNDS
    ]
    assert sum(refunds) == Decimal("90.00")


def test_the_certified_income_must_be_in_the_other_employment_income() -> None:
    """The CU income is part of the income beyond this employment."""
    with pytest.raises(InvalidInputError) as error:
        CurrentYearTaxFacts(
            tax_year=2026,
            other_employment_income=Decimal(100),
            other_employment_inps_base=Decimal(0),
            other_income=Decimal(0),
            main_dwelling_income=Decimal(0),
            exempt_regime_income=Decimal(0),
            estimated_on=_HIRED,
            quality=IncomeEstimateQuality.DECLARED,
            prior_employers=(_PRIOR,),
        )
    assert error.value.field == "CurrentYearTaxFacts.prior_employers"


@pytest.mark.parametrize(
    "field",
    [
        "taxable",
        "irpef_withheld",
        "trattamento_paid",
        "regional_surtax_withheld",
        "municipal_advance_withheld",
        "municipal_surtax_withheld",
        "somma_esente_paid",
    ],
)
def test_a_negative_certified_amount_is_rejected(field: str) -> None:
    """Every CU amount is non-negative."""
    values = {
        "spell": _PRIOR.spell,
        "taxable": Decimal(1),
        "irpef_withheld": Decimal(1),
        "trattamento_paid": Decimal(1),
        "regional_surtax_withheld": Decimal(1),
        "municipal_advance_withheld": Decimal(1),
        "municipal_surtax_withheld": Decimal(1),
        "somma_esente_paid": Decimal(1),
    } | {field: Decimal(-1)}
    with pytest.raises(InvalidInputError) as error:
        PriorEmployerIncome(**values)  # type: ignore[arg-type]
    assert error.value.field == f"PriorEmployerIncome.{field}"


def test_the_trattamento_the_other_payer_paid_is_recovered() -> None:
    """100.00 paid and not due on the total: recovered in eight installments.

    D.L. 3/2020: a trattamento recovered above 60.00 is withheld in eight
    installments, 12.50 on the conguaglio; the year's account counts it.
    """
    paid = replace(_PRIOR, trattamento_paid=Decimal(100))
    result = _conguaglio((paid,))

    assert result.tax_computation.trattamento_integrativo == Decimal("-12.50")
    account = result.closing_state.cash.trattamento
    assert account.recognized == Decimal(100)
    assert account.recovered == Decimal("12.50")


def _balance(result: PeriodResult, component: str) -> Decimal | None:
    (decision,) = (
        d
        for d in result.decisions
        if d.reason_code == "deferred_to_installments"
        and d.inputs["component"] == component
    )
    return decision.amount


def test_the_surtax_of_the_total_less_what_the_other_payer_withheld() -> None:
    """Milano: 23393.32 of income; 30.00 and 10.00 withheld before (CU 546, 548).

    3500.00 earned elsewhere, for a total above the 23000.00 Milano exempts:
    19893.32 + 3500.00.  Regional 15000.00 x 1.23% + 8393.32 x 1.58% =
    317.11, municipal 0.80%, 187.15: 287.11 and 177.15 for the installments.
    """
    earlier = replace(_PRIOR, taxable=Decimal(3500))
    withheld = replace(
        earlier,
        regional_surtax_withheld=Decimal(30),
        municipal_surtax_withheld=Decimal(10),
    )
    taken, plain = _conguaglio((withheld,)), _conguaglio((earlier,))

    assert _balance(plain, "regional_balance") == Decimal("317.11")
    assert _balance(taken, "regional_balance") == Decimal("287.11")
    assert _balance(plain, "municipal_balance") == Decimal("187.15")
    assert _balance(taken, "municipal_balance") == Decimal("177.15")


def test_the_somma_esente_the_other_payer_paid_is_recovered() -> None:
    """100.00 paid and not due on the total: set against the deduction due instead.

    AdE circ. 4/E/2025 par. 1.2, p. 17: the somma esente not due because the
    ulteriore detrazione is, is recovered "al netto dell'ulteriore detrazione
    fiscale spettante".  The conguaglio gives 1,000.00 of it: nothing is put off.
    """
    result = _conguaglio((replace(_PRIOR, somma_esente_paid=Decimal(100)),))

    account = result.closing_state.cash.somma_esente
    assert account.recognized == Decimal(100)
    assert account.recovered == Decimal(100)
    assert account.reason == "overpayment_recovered"
    assert result.closing_state.cash.ulteriore_detrazione.net == Decimal(1000)
    assert result.closing_state.cash.obligations.recoveries == ()
