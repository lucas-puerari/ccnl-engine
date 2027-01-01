"""Cooperative sociali art. 54.2 and 60: the leave a year accrues.

Art. 60: 26 days of ferie and 4 days of permesso for the abolished
festivities.  Art. 54.2: the night workers take 26 hours a year more as
paid permits; the other workers none.  The yearly twelfths of a credited
month are the yearly amounts.
"""

from decimal import Decimal

from italian_payroll_engine.leave.permit.models import PermitHours


def test_a_bucket_may_have_no_base_hours() -> None:
    """A tier of 0 hours is valid: the hours come from its extra hours."""
    assert PermitHours(hours=Decimal(0)).hours == Decimal(0)
