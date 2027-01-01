"""Hand oracle: the Mobilità AF shift allowance by rotation, and its trasferta.

Renewal of 22 May 2025, art. 81 punto 1 (PDF pp. 131-132), for each day of
presence from 1 August 2025: 2.20 in rotations over the 24 hours, 2.45 in
uncadenced rotations, 1.30 in rotations over two daily periods.  Art. 77
(PDF pp. 124-125): over 12 hours away 35.00 a day, over 4 and up to 12 hours
16.00, abroad 30% more (45.50 and 20.80).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.inputs import ShiftWorkEvent

pytestmark = pytest.mark.census("trasporto-ferroviario-agens")
_DAY = date(2026, 3, 10)


def test_the_service_must_be_a_code() -> None:
    """A blank rotation is rejected."""
    with pytest.raises(InvalidInputError, match=r"ShiftWorkEvent\.service"):
        ShiftWorkEvent(_DAY, hours=Decimal(8), service=" ")
