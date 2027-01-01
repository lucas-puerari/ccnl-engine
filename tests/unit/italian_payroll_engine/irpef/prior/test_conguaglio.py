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

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    CurrentYearTaxFacts,
    IncomeEstimateQuality,
)
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome

_HIRED = date(2026, 4, 1)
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
