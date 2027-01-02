"""The net sickness target deducts contributions at the worked minimum."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.pay.reference.minimum.rules import NetPayReference

_D = Decimal


@pytest.mark.parametrize(
    ("gross", "minimum", "whole_euro", "expected"),
    [
        ("1511.50", "1511.49", True, False),
        ("1511.48", "1511.49", True, False),
        ("1511.49", "1511.50", True, True),
        ("1511.48", "1511.49", False, True),
    ],
)
def test_only_a_minimum_that_changes_the_rounded_base_changes_the_target(
    gross: str,
    minimum: str,
    *,
    whole_euro: bool,
    expected: bool,
) -> None:
    """The rounded bases, not just their unrounded cents, must differ."""
    ref = NetPayReference(_D(gross), _D(minimum), whole_euro)
    assert ref.raises_base() is expected


def test_gross_equivalent_uses_the_two_different_contribution_bases() -> None:
    """1,461.14 - 147.42 = 224.79 + 1,206.69 - 117.76: gross offset 254.45."""
    ref = NetPayReference(_D("1461.14"), _D("1511.38"), True)
    rate = _D("0.0975667")
    assert ref.grossed(_D("224.79"), rate, _D(0)) == _D("254.45")
    # The next segment starts at 1,206.69 without the floor. Replacing
    # another 20.00 yields 1,184.55 less 115.62 (base 1,185), plus 20.00.
    after = ref.advance(_D("-254.45"), insured=True)
    assert after == NetPayReference(_D("1206.69"), _D(0), True)
    assert after.grossed(_D("20"), rate, _D(0)) == _D("22.14")
    assert ref.advance(_D("-10"), insured=False) == NetPayReference(
        _D("1451.14"),
        _D("1511.38"),
        True,
    )


def test_keep_an_ordinary_pay_cut_in_the_net_target() -> None:
    """100 less a cut of 10 and 12 withholding; 15 INPS leaves 70 gross at 10%."""
    ref = NetPayReference(_D(100), _D(120), False)
    assert ref.grossed(_D(15), _D("0.1"), _D(-10)) == _D(20)
    # If the allowance itself already exceeds the target, no top-up is needed.
    assert ref.grossed(_D(100), _D("0.1"), _D(-10)) == _D(90)
