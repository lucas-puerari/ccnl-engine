"""Validation of income certified by a prior employer."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome


@pytest.mark.parametrize(("field", "value"), [("spell", 42), ("taxable", Decimal(-1))])
def test_invalid_facts_identify_field_and_feature(field: str, value: object) -> None:
    """Invalid certified facts identify their owner and tax feature."""
    values = {
        "spell": EmploymentSpell(date(2026, 1, 1), date(2026, 3, 31), fixed_term=False),
        "taxable": Decimal(0),
        "irpef_withheld": Decimal(0),
        "trattamento_paid": Decimal(0),
        "regional_surtax_withheld": Decimal(0),
        "municipal_advance_withheld": Decimal(0),
        "municipal_surtax_withheld": Decimal(0),
        "somma_esente_paid": Decimal(0),
    }
    values[field] = value
    with pytest.raises(InvalidInputError) as error:
        PriorEmployerIncome(**values)  # type: ignore[arg-type]
    assert error.value.field == f"PriorEmployerIncome.{field}"
    assert error.value.feature == "additional_irpef_base"
