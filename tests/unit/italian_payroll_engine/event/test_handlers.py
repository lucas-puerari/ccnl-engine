"""Tax and contribution base deltas from event treatment."""

from decimal import Decimal

import pytest

from italian_payroll_engine.event.handlers import _treatment_deltas
from italian_payroll_engine.pay_item.treatment.models import EventTreatment


@pytest.mark.parametrize(
    ("irpef", "expected_irpef"), [(True, Decimal(25)), (False, Decimal(0))]
)
def test_only_irpef_taxable_events_add_gross_to_the_irpef_base(
    irpef: bool, expected_irpef: Decimal
) -> None:
    """For a €25 event, only IRPEF treatment decides whether €25 is taxable."""
    treatment = EventTreatment(inps=True, tfr=False, irpef=irpef)

    _, _, irpef_delta = _treatment_deltas(treatment, Decimal(25))

    assert irpef_delta == expected_irpef
