"""Tests for the fixed-term daily share threshold."""

import pytest

from italian_payroll_engine.sickness.integration.share.models import FixedTermDailyShare


@pytest.mark.parametrize(("worked", "eligible"), [(None, False), (0, False), (1, True)])
def test_work_streak_requires_certified_days(
    worked: int | None, eligible: bool
) -> None:
    """One required day is not met by zero or unknown days."""
    share = FixedTermDailyShare(from_day=2, annual_max_days=45, continuous_work_days=1)

    assert share.has_work_streak(worked) is eligible
