"""Bundled sugar award: 1,204.74 + 515.31 + 10.33 + 65.70 = EUR 1,796.08.

The 25-year clerical award is EUR 1,796.08; the manual award is
200 x 1,796.08 / 174 = EUR 2,064.46, rounded to cents (punto 14, PDF p.
212: the normal hourly pay is the monthly one over 174, not the 173 of
Art. 51).  The preceding month and the other food-industry branches pay
EUR 0.  This monthly chain is an approximation of normal pay, not an
additional source wage table.

An employment ending before 25 years by death or permanent incapacity
settles the ratei of 8 hours (operai) or 7 hours (impiegati) a whole year
(punto 25, second paragraph, PDF p. 230).
"""

from datetime import date

import pytest

from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
)
from italian_payroll_engine.errors import InvalidInputError


def test_permanent_incapacity_is_a_bool() -> None:
    """Any other value is rejected."""
    with pytest.raises(InvalidInputError, match="permanent_incapacity"):
        EmploymentPeriod(started_on=date(2001, 4, 15), permanent_incapacity="yes")  # type: ignore[arg-type]
