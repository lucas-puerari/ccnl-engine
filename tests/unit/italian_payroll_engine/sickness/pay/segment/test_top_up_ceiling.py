"""The ceiling of the top-up of an equivalent week, and the INPS cent carried."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.segment.rules import _factor, _segment_pay
from italian_payroll_engine.sickness.term.rules import SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules


_D = Decimal
_MODULE = "italian_payroll_engine.sickness.pay.segment.rules."
_DAY = date(2026, 11, 16)
_TERMS = SicknessTerms(employee_rate=_D("0.2"))


def _rules(*, net_basis: bool, gross_holiday: bool = False) -> SickPayRules:
    holiday = SimpleNamespace(gross_basis=True) if gross_holiday else None
    ccnl = SimpleNamespace(
        net_basis=net_basis,
        holiday=holiday,
        day_bands=(),
        employer_share=None,
        rate_of_integration=False,
    )
    return cast(
        "SickPayRules",
        SimpleNamespace(
            ccnl=ccnl, holidays=frozenset({_DAY}), indemnity_additions=None
        ),
    )


@pytest.mark.parametrize(
    ("net_basis", "gross", "factor"),
    [(True, False, "0.8"), (True, True, "1"), (False, False, "1"), (False, True, "1")],
)
def test_only_a_net_target_leaves_out_the_contributions(
    *, net_basis: bool, gross: bool, factor: str
) -> None:
    """The worker pays 20% on a top-up that aims at the net pay."""
    assert _factor((_rules(net_basis=net_basis), _TERMS), gross=gross) == _D(factor)


@pytest.mark.parametrize(
    ("gross_holiday", "ceiling"),
    [
        # Half of the 40.00 of INPS over 0.8 is 25.00: 200.00 - 25.00.
        (False, ("175.00", "200.00", "25", "0.8")),
        # A gross target counts the 40.00 as they are.
        (True, ("160.00", "200.00", "40", "1")),
    ],
)
def test_an_equivalent_week_measures_its_ceiling_on_the_target(
    monkeypatch: pytest.MonkeyPatch,
    ceiling: tuple[str, ...],
    *,
    gross_holiday: bool,
) -> None:
    """EUR 200 of ordinary pay, INPS 50% of the EUR 80 of the usual quota."""
    seen: list[tuple[Decimal, ...]] = []

    def keep(*amounts: Decimal) -> Decimal:
        seen.append(amounts)
        return amounts[0]

    monkeypatch.setattr(_MODULE + "limited_top_up", keep)
    segment = SickDaySegment(_DAY, _DAY, 4, SickDayKind.INDEMNIFIED, _D("0.5"), _D(1))
    rules = (_rules(net_basis=True, gross_holiday=gross_holiday), _TERMS)

    paid = _segment_pay(
        segment, _D(200), rules, excluded=False, counted=_D("0.5"), insurer_quota=_D(80)
    )
    assert seen == [tuple(map(_D, ceiling))]
    assert paid == (_D(40), _D(ceiling[0]), _D(0))

    _segment_pay(segment, _D(80), rules, excluded=False, insurer_quota=_D(80))
    assert len(seen) == 1
