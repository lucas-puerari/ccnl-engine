"""Turismo art. 155: four hours paid for each service and the territorial rate.

Art. 155 c. 3 of the CCNL of 20 February 2010: 'il compenso orario
omnicomprensivo lordo rapportato ad un servizio minimo di quattro ore';
each separate service is paid at least four hours (maintainer decision of
2026-12-07, worker-favourable reading).  Level 5 from May 2026: 14.85.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import ContributableHours

pytestmark = pytest.mark.legal_scenario


def test_services_must_sum_to_the_hours() -> None:
    """The services are the hours of the month, split."""
    with pytest.raises(InvalidInputError, match="must sum to value 7"):
        ContributableHours(Decimal(7), services=(Decimal(2), Decimal(4)))
    with pytest.raises(InvalidInputError, match=r"services\[0\]"):
        ContributableHours(Decimal(0), services=(Decimal(0),))
    listed: list[Decimal] = [Decimal(2), Decimal(4)]
    hours = ContributableHours(Decimal(6), services=listed)  # type: ignore[arg-type]
    assert hours.services == (Decimal(2), Decimal(4))
