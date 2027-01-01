"""Totals, decision and move-out of the earlier employments a conguaglio takes in.

Two earlier employments of the year, certified by their CU: 3000.00 and
1000.00 of taxable income, 4000.00 in all (art. 23 c. 4 DPR 600/1973).  Their
withholdings and trattamento paid add up as stated in each test.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.cash.account.models import TaxYtd
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.irpef.other_income.inputs import (
    CurrentYearTaxFacts,
    IncomeEstimateQuality,
)
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome
from italian_payroll_engine.irpef.prior.rules import (
    PriorTotals,
    conguaglio_facts,
    conguaglio_intake,
    prior_decision,
    prior_spells,
    prior_totals,
    surtax_withheld,
    taken_in,
)

_D = Decimal
_DAY = date(2026, 4, 1)


def _employer(
    first: date, last: date, taxable: int, irpef: int, trattamento: int
) -> PriorEmployerIncome:
    """Return the CU of an earlier employment, the surtaxes and somma esente set.

    Returns:
        The earlier employment.
    """
    return PriorEmployerIncome(
        spell=EmploymentSpell(first, last, fixed_term=False),
        taxable=_D(taxable),
        irpef_withheld=_D(irpef),
        trattamento_paid=_D(trattamento),
        regional_surtax_withheld=_D(30),
        municipal_advance_withheld=_D(40),
        municipal_surtax_withheld=_D(50),
        somma_esente_paid=_D(60),
    )


_FIRST = _employer(date(2026, 1, 1), date(2026, 3, 31), 3000, 2000, 100)
_SECOND = _employer(date(2026, 1, 1), date(2026, 2, 28), 1000, 500, 200)


def _facts(
    prior: tuple[PriorEmployerIncome, ...], other_employment_income: int
) -> CurrentYearTaxFacts:
    """Return the facts of the year with the given other employment income.

    Returns:
        The facts, earlier employments attached.
    """
    return CurrentYearTaxFacts(
        tax_year=2026,
        other_employment_income=_D(other_employment_income),
        other_employment_inps_base=_D(other_employment_income),
        other_income=_D(0),
        main_dwelling_income=_D(0),
        exempt_regime_income=_D(0),
        estimated_on=_DAY,
        quality=IncomeEstimateQuality.DECLARED,
        prior_employers=prior,
    )


def test_prior_totals_add_every_earlier_employment() -> None:
    """Taxable 3000 + 1000, IRPEF 2000 + 500, trattamento 100 + 200.

    The surtaxes add 30 + 30, 40 + 40 and 50 + 50; the somma esente 60 + 60.
    """
    totals = prior_totals(_facts((_FIRST, _SECOND), 4000))
    assert totals == PriorTotals(
        taxable=_D(4000),
        irpef_withheld=_D(2500),
        trattamento_paid=_D(300),
        regional_surtax=_D(60),
        municipal_advance=_D(80),
        municipal_surtax=_D(100),
        somma_esente=_D(120),
    )


def test_prior_totals_without_facts_are_zero() -> None:
    """No facts, nothing taken in."""
    assert prior_totals(None) == PriorTotals()


@pytest.mark.parametrize(
    "field",
    [
        "taxable",
        "irpef_withheld",
        "trattamento_paid",
        "regional_surtax",
        "municipal_advance",
        "municipal_surtax",
        "somma_esente",
    ],
)
def test_prior_totals_without_earlier_employments_are_decimal(field: str) -> None:
    """An empty set of certificates still produces Decimal money amounts."""
    assert isinstance(getattr(prior_totals(_facts((), 0)), field), Decimal)


def test_prior_spells_without_facts_are_empty() -> None:
    """Without tax facts there are no earlier employment days to count."""
    assert prior_spells(None) == ()


def test_conguaglio_facts_move_the_taken_in_income_out() -> None:
    """5,000 of other employment income less the 4,000 taken in leaves 1,000."""
    moved = conguaglio_facts(_facts((_FIRST, _SECOND), 5000))
    assert moved.other_employment_income == _D(1000)
    assert moved.prior_employers == ()


def test_prior_decision_is_final_with_the_taken_in_taxable_as_amount() -> None:
    """The amount is the taxable income taken in, under art. 23 c. 4 of the year."""
    decision = prior_decision(prior_totals(_facts((_FIRST, _SECOND), 4000)), 2026)
    assert decision is not None
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "prior_employment_conguagliated"
    assert decision.amount == _D(4000)
    assert decision.rule_version == "2026"
    assert decision.inputs == {
        "irpef_withheld": "2500",
        "trattamento_paid": "300",
        "somma_esente_paid": "120",
        "surtax_withheld": "240",
    }


def test_conguaglio_does_not_take_in_amounts_after_the_year_is_settled() -> None:
    """Amounts certified by the earlier payer count only at the first settlement."""
    facts = _facts((_FIRST,), 3000)
    intake = conguaglio_intake(facts, (), conguaglio=True, settled=True)
    assert intake.prior == PriorTotals()


def test_surtax_withheld_adds_the_earlier_municipal_advance() -> None:
    """CU 547: 5 withheld here plus 2 withheld earlier gives 7 of advance."""
    tax = TaxYtd(surtax=_D(10), municipal_advance=_D(5))
    prior = PriorTotals(municipal_advance=_D(2))

    assert surtax_withheld(tax, prior).municipal_advance == _D(7)


def test_prior_decision_identifies_the_legal_rule_for_combining_employments() -> None:
    """The audit record identifies DPR 600/1973, art. 23, comma 4."""
    decision = prior_decision(PriorTotals(taxable=_D(1)), 2026)
    assert decision is not None
    assert decision.rule == "dpr-600-1973-art23-c4"


def test_prior_decision_is_none_when_nothing_is_taken_in() -> None:
    """No earlier employment, no decision."""
    assert prior_decision(PriorTotals(), 2026) is None


def test_taken_in_sums_the_withholdings_of_the_decisions() -> None:
    """IRPEF withheld 2500 and trattamento 300 from the decisions of the run."""
    first = prior_decision(PriorTotals(taxable=_D(3000), irpef_withheld=_D(2000)), 2026)
    second = prior_decision(
        PriorTotals(taxable=_D(1000), irpef_withheld=_D(500), trattamento_paid=_D(300)),
        2026,
    )
    assert first is not None
    assert second is not None
    decisions = (first, second)
    assert taken_in(decisions, "irpef_withheld") == _D(2500)
    assert taken_in(decisions, "trattamento_paid") == _D(300)


def test_taken_in_of_no_decision_is_zero() -> None:
    """No decision of the run takes anything in."""
    assert taken_in((), "irpef_withheld") == _D(0)


def test_taken_in_of_no_decision_is_decimal() -> None:
    """With no decisions, the empty sum is still a Decimal withholding."""
    assert isinstance(taken_in((), "irpef_withheld"), Decimal)
