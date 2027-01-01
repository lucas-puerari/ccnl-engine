"""The days after the statutory 90, across months and at a rate below 1.

Commercio level 4, hired in 2025: 1257.46 + 524.22 = 1781.68 a month.  The
run deducts whole days at 1/26 of each element, together: five days are
5 x 48.3638 = 241.82 and 5 x 20.1623 = 100.81, 342.63; one day 68.52; two
days 96.73 + 40.32 = 137.05.  Four hours at 1781.68 / 168 are 42.42.  The
INPS daily base is 1781.68 x 14 / 12 / 30 = 69.287556.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from tests.integration.italian_payroll_engine.absence.insured.violence.test_leave import (  # noqa: E501
    _WEEK,
    _leave,
    _run,
)

pytestmark = pytest.mark.legal_scenario


def test_two_leaves_sharing_a_day_are_refused() -> None:
    """A day in two events would be paid twice."""
    first = _leave(days=_WEEK[:2])
    second = _leave(days=_WEEK[1:3], days_taken_before=Decimal(2))
    with pytest.raises(InvalidInputError, match="are in another such event"):
        _run(first, second)


def test_the_same_leave_twice_in_one_run_is_refused() -> None:
    """Two equal copies in one run pay the days twice."""
    leave = _leave(days=_WEEK[:2])
    with pytest.raises(InvalidInputError, match="is stated twice in one run"):
        _run(leave, leave)
