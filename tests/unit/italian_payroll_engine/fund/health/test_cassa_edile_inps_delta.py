"""How the sums paid to a Cassa Edile move the INPS base (L. 153/1969 art. 12 c. 6).

The employer and worker shares enter at the share; the worker share,
withheld from a pay already in the base, leaves it in full.  A sum outside
the share moves nothing: the worker share stays in the base in full.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.fund.health.rules import cassa_edile_inps_delta

_D = Decimal


@pytest.mark.parametrize(
    ("employer", "employee", "share", "delta"),
    [
        pytest.param("30", "10", "0.15", "-4.00", id="both-at-15"),
        pytest.param("108.91", "0", "0.15", "16.3365", id="employer-only"),
        pytest.param("0", "7.89", "0.15", "-6.7065", id="worker-only"),
        pytest.param("30", "10", "1", "30", id="whole-share"),
        pytest.param("30", "10", "0.5", "10.0", id="half-share"),
        pytest.param("30", "10", "0", "0", id="no-share"),
        pytest.param("0", "0", "0.15", "0", id="nothing-paid"),
    ],
)
def test_the_delta(employer: str, employee: str, share: str, delta: str) -> None:
    """``(employer + employee) * share - employee``, zero without a share."""
    assert cassa_edile_inps_delta(_D(employer), _D(employee), _D(share)) == _D(delta)


def test_a_negative_share_is_no_share() -> None:
    """A share below zero, which no model admits, moves nothing."""
    assert cassa_edile_inps_delta(_D(30), _D(10), _D("-0.15")) == 0
