"""Signed 2025 renewal, Art. 2, PDF pp. 19-20: apprentice sickness.

At level I (EUR 1,614.73 in January 2026), a day at 1/26 is
EUR 62.105; 75% of that is EUR 46.58 before net and INPS adjustments.
The employer pays only the balance above the insurer's indemnity.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_apprentice_sickness_top_up_and_comporto() -> None:
    """Two months of integration, six of protection, eight for disability."""
    work = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert work is not None
    sick = work.apprentice_sickness_rules
    assert sick is not None
    assert sick.full_pay_integration_rate == Decimal("0.75")
    assert sick.carenza_integration_rate == Decimal("0.75")
    assert sick.net_basis
    assert sick.integration_follows_indemnity
    assert sick.after_probation == "apprentices"
    assert sick.cumulation is not None
    assert sick.cumulation.bands[0].full_pay_days == 61
    assert sick.cumulation.bands[0].comporto_days == 183
    assert sick.cumulation.reduced_integration_rate == Decimal(0)
    assert sick.cumulation.disability is not None
    # Art. 70 p. 38: the renewal takes effect on 1 January, not at signature.
    # Art. 2 p. 22: the pre-existing apprentice cohort retains the 2023 rules.
    assert sick.cumulation.disability.extra_days(0, date(2025, 12, 10)) == 0
    assert sick.cumulation.disability.extra_days(0, date(2025, 12, 31)) == 0
    assert sick.cumulation.disability.extra_days(0, date(2026, 1, 1)) == 61
    assert Decimal("1614.73") / 26 * Decimal("0.75") > Decimal("46.57")
    assert Decimal("1614.73") / 26 * Decimal("0.75") < Decimal("46.59")
