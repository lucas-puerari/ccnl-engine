"""Esercizi cinematografici art. 64: '50% della integrazione datoriale'.

From day 181 to 360 of the 36-month count the employer pays half of what
tops the insurer up to the full pay.  Daily pay 100, INPS 60 (80% of a
lower base): half of 100 - 60 = 20, total 80 (not 50, nor the INPS 60).
On the net basis of the CCNL the INPS share is first grossed up by the
worker's rate: 60 / (1 - 0.0975667) = 66.49, half of 100 - 66.49 = 16.76.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.reduced.rules import reduced_integration

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules


def _rules() -> SicknessRules:
    work = load_ccnl("esercizi-cinematografici-anec").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    return work.sickness_rules


_SICK = _rules()


def _segment(inps: str, worker: str) -> SickDaySegment:
    return SickDaySegment(
        date(2026, 2, 2),
        date(2026, 2, 2),
        181,
        SickDayKind.INDEMNIFIED,
        Decimal(inps),
        Decimal(worker),
    )


@pytest.mark.census("esercizi-cinematografici-anec")
def test_half_of_the_gap_to_the_full_pay() -> None:
    """INPS share 60 of 100: the employer pays 20, then 16.76 grossed up."""
    segment = _segment("0.8", "0.9")
    assert _SICK.rate_of_integration
    assert reduced_integration(segment, _SICK, Decimal(100), Decimal(60)) == Decimal(
        "20.00"
    )
    grossed = (Decimal(60) / (1 - Decimal("0.0975667"))).quantize(Decimal("0.01"))
    assert grossed == Decimal("66.49")
    assert reduced_integration(segment, _SICK, Decimal(100), grossed) == Decimal(
        "16.76"
    )


def test_without_the_insurer_half_the_pay() -> None:
    """A day INPS no longer pays: half of 100."""
    assert reduced_integration(
        _segment("0", "0.5"), _SICK, Decimal(100), Decimal(0)
    ) == Decimal("50.00")


def test_a_full_day_and_the_rates_of_the_pay_keep_the_ordinary_rule() -> None:
    """A day paid in full, or a CCNL whose rates are of the pay: no share."""
    assert (
        reduced_integration(_segment("0.8", "1"), _SICK, Decimal(100), Decimal(60))
        is None
    )
    of_pay = _SICK.model_copy(update={"rate_of_integration": False})
    assert (
        reduced_integration(_segment("0.8", "0.9"), of_pay, Decimal(100), Decimal(60))
        is None
    )
    assert (
        reduced_integration(_segment("1", "1"), _SICK, Decimal(100), Decimal(100))
        is None
    )


@pytest.mark.parametrize(
    ("insurer_rate", "worker_rate", "insurer", "expected"),
    [(".4", ".6", "30", Decimal(25)), (".8", ".7", "80", None)],
)
def test_reduced_share_uses_the_stated_full_pay_target(
    insurer_rate: str, worker_rate: str, insurer: str, expected: Decimal | None
) -> None:
    """Half of 80 less 30 is 25; an insurer at the target leaves no gap to share."""
    sick = _SICK.model_copy(update={"full_pay_integration_rate": Decimal(".8")})
    assert (
        reduced_integration(
            _segment(insurer_rate, worker_rate), sick, Decimal(100), Decimal(insurer)
        )
        == expected
    )
