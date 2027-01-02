"""Amounts paid for a sickness segment."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.reference.minimum.rules import NetPayReference
from italian_payroll_engine.sickness.pay.segment.rules import (
    _gross_target,
    _grossed,
    _segment_pay,
)
from italian_payroll_engine.sickness.term.rules import SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules


def _segment(first: int, last: int, kind: SickDayKind) -> SickDaySegment:
    return SickDaySegment(
        first=date(2026, 7, first),
        last=date(2026, 7, last),
        first_index=first,
        kind=kind,
        inps_rate=Decimal(0),
        worker_rate=Decimal(1),
    )


def _rules(*, net_basis: bool, rate_of_integration: bool = False) -> SickPayRules:
    return cast(
        "SickPayRules",
        SimpleNamespace(
            ccnl=SimpleNamespace(
                net_basis=net_basis,
                holiday=None,
                day_bands=(),
                employer_share=None,
                rate_of_integration=rate_of_integration,
                full_pay_integration_rate=Decimal(1),
            ),
            holidays=frozenset(),
            indemnity_additions=None,
        ),
    )


def test_net_basis_grosses_up_the_inps_share() -> None:
    """274.11 / (1 - 0.0976) = 303.758..., 303.76; the gross basis keeps it."""
    terms = SicknessTerms(employee_rate=Decimal("0.0976"))
    share = Decimal("274.11")
    assert _grossed(share, _rules(net_basis=True), terms) == Decimal("303.76")
    assert _grossed(share, _rules(net_basis=False), terms) == share


def test_only_the_counted_part_of_the_share_is_grossed_up() -> None:
    """274.11 * 0.5 = 137.055: 137.06, or 151.88 over 0.9024."""
    terms = SicknessTerms(employee_rate=Decimal("0.0976"))
    share, half = Decimal("274.11"), Decimal("0.5")
    net, gross = _rules(net_basis=True), _rules(net_basis=False)
    assert _grossed(share, net, terms, half) == Decimal("151.88")
    assert _grossed(share, gross, terms, half) == Decimal("137.06")


def test_worked_minimum_only_changes_the_gross_equivalent_of_a_net_benefit() -> None:
    """100 ordinary gross less 12 INPS leaves 88, or 87.99 after the benefit."""
    ref = NetPayReference(Decimal(100), Decimal(120), False)
    terms = SicknessTerms(employee_rate=Decimal("0.10"))
    net, gross = _rules(net_basis=True), _rules(net_basis=False)
    # With no benefit the actual month keeps the minimum; there is no offset.
    assert _grossed(Decimal(0), net, terms, reference=ref) == 0
    # 97.77 minus 9.78 INPS leaves 87.99; the offset is 100 - 97.77.
    share, half = Decimal("0.02"), Decimal("0.50")
    assert _grossed(share, net, terms, half, reference=ref) == Decimal("2.23")
    assert _grossed(share, gross, terms, half, reference=ref) == Decimal("0.01")


def _paid(
    kind: SickDayKind, *, inps_direct: bool = False
) -> tuple[Decimal, Decimal, Decimal]:
    segment = replace(
        _segment(4, 10, kind),
        inps_rate=Decimal("0.5"),
        inps_direct=inps_direct,
    )
    rules = (_rules(net_basis=False), SicknessTerms())
    return _segment_pay(segment, Decimal("300.00"), rules, excluded=False)


def test_the_employer_advances_the_inps_share_unless_inps_pays_it() -> None:
    """INPS 50% of 300.00: advanced, or paid by INPS directly; the top-up stays."""
    assert _paid(SickDayKind.INDEMNIFIED) == (
        Decimal("150.00"),
        Decimal("150.00"),
        Decimal(0),
    )
    assert _paid(SickDayKind.INDEMNIFIED, inps_direct=True) == (
        Decimal(0),
        Decimal("150.00"),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("ccnl_rate", "inps_base", "top_up"),
    [
        (None, "40.00", "13.33"),
        ("0.5", "40.00", "0"),
        ("0", "40.00", "0"),
        ("0.5", "30.00", "10.01"),
    ],
    ids=["the-inps-rate", "half-below-inps", "nothing", "half-above-inps"],
)
def test_a_half_pay_is_set_against_the_indemnity(
    ccnl_rate: str | None, inps_base: str, top_up: str
) -> None:
    """Seven days, 300.00 of pay of the working ones, INPS at 66.66%.

    On 40.00 a day INPS pays 186.65: above the half pay, 150.00, and 13.33
    under 66.66% of the pay, 199.98, which the CCNL does not owe.  On 30.00 a
    day it pays 139.99 and the half pay adds 10.01.
    """
    segment = replace(
        _segment(4, 10, SickDayKind.INDEMNIFIED),
        inps_rate=Decimal("0.6666"),
        worker_rate=Decimal("0.6666"),
        ccnl_rate=None if ccnl_rate is None else Decimal(ccnl_rate),
    )
    rules = (_rules(net_basis=False), SicknessTerms())

    _, integration, _ = _segment_pay(
        segment,
        Decimal("300.00"),
        rules,
        excluded=False,
        inps_base=Decimal(inps_base),
    )

    assert integration == Decimal(top_up)


@pytest.mark.parametrize(
    ("inps_base", "expected"),
    [(None, ("0", "100")), ("20", ("10.00", "90.00"))],
)
def test_equivalent_pay_nets_only_what_the_insurer_pays(
    inps_base: str | None, expected: tuple[str, str]
) -> None:
    """EUR 100 of equivalent pay less INPS: nothing, or half of EUR 20 a day."""
    segment = replace(_segment(4, 4, SickDayKind.INDEMNIFIED), inps_rate=Decimal("0.5"))
    rules = (_rules(net_basis=False), SicknessTerms())
    paid = _segment_pay(
        segment,
        Decimal(100),
        rules,
        excluded=False,
        inps_base=None if inps_base is None else Decimal(inps_base),
        insurer_quota=Decimal(0),
    )
    assert paid == (*map(Decimal, expected), Decimal(0))


def test_equivalent_pay_preserves_a_reduced_integration_rate() -> None:
    """Half of a EUR 150 shortfall is EUR 75; INPS still pays EUR 50."""
    segment = replace(
        _segment(4, 4, SickDayKind.INDEMNIFIED),
        inps_rate=Decimal("0.5"),
        worker_rate=Decimal("0.75"),
    )
    rules = (_rules(net_basis=False, rate_of_integration=True), SicknessTerms())
    paid = _segment_pay(
        segment,
        Decimal(200),
        rules,
        excluded=False,
        insurer_quota=Decimal(100),
    )
    assert paid == (Decimal(50), Decimal(75), Decimal(0))


def test_the_carenza_is_paid_by_the_employer_alone() -> None:
    """No INPS share is advanced on the waiting days, whatever their rate."""
    assert _paid(SickDayKind.CARENZA) == (Decimal(0), Decimal(0), Decimal("300.00"))


def test_past_the_comporto_inps_alone_pays() -> None:
    """Art. 2110 c.c.: the INPS 50% of 300.00 advanced, no CCNL top-up."""
    assert _paid(SickDayKind.BEYOND_COMPORTO) == (
        Decimal("150.00"),
        Decimal(0),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("category", "share"),
    [
        (WorkerCategory.OPERAIO, Decimal("60.00")),
        (WorkerCategory.IMPIEGATO, Decimal("70.00")),
    ],
)
def test_the_inps_base_pays_the_days_inps_pays(
    category: WorkerCategory, share: Decimal
) -> None:
    """4-10 July 2026, base 20 at 50%: an operaio loses Sunday 5 July.

    Without the holiday list no day is a holiday: 6 or 7 days of 10.00.
    """
    segment = replace(
        _segment(4, 10, SickDayKind.INDEMNIFIED), inps_rate=Decimal("0.5")
    )
    rules = (_rules(net_basis=False), SicknessTerms(category=category))

    inps, _, _ = _segment_pay(
        segment, Decimal("300.00"), rules, excluded=False, inps_base=Decimal(20)
    )

    assert inps == share


@pytest.mark.parametrize(
    ("threshold", "rate", "gross"),
    [(None, "1", True), (5, "1", False), (5, "0.80", True)],
)
def test_retroactive_full_pay_does_not_use_the_reduced_band_gross_target(
    threshold: int | None, rate: str, gross: bool
) -> None:
    """The dated band remains gross unless retroactive full pay replaces it."""
    band = SimpleNamespace(gross_basis=True, holds=lambda index: index == 4)
    rules = cast(
        "SickPayRules",
        SimpleNamespace(
            ccnl=SimpleNamespace(
                holiday=None, day_bands=(band,), full_from_first_day_over=threshold
            )
        ),
    )
    segment = replace(
        _segment(4, 4, SickDayKind.INDEMNIFIED), worker_rate=Decimal(rate)
    )
    assert _gross_target(segment, rules) is gross


def test_holiday_top_up_uses_pre_reduction_insurer_share_without_rounding_credit() -> (
    None
):
    """€20.01 advanced; €100 gross target less €50 before the loss gives €50."""
    segment = replace(
        _segment(4, 4, SickDayKind.INDEMNIFIED),
        inps_rate=Decimal("0.20"),
        worker_rate=Decimal("0.70"),
        lost=Decimal("0.30"),
    )
    rules = cast(
        "SickPayRules",
        SimpleNamespace(
            holidays=frozenset({segment.first}),
            indemnity_additions=None,
            ccnl=SimpleNamespace(
                holiday=SimpleNamespace(gross_basis=True, rate=Decimal(1)),
                employer_share=Decimal("0.25"),
            ),
        ),
    )
    assert _segment_pay(
        segment,
        Decimal(100),
        (rules, SicknessTerms()),
        excluded=False,
        rounding=Decimal("0.01"),
    ) == (Decimal("20.01"), Decimal(50), Decimal(0))


@pytest.mark.parametrize(
    ("kind", "treatment", "paid"),
    [
        (SickDayKind.CARENZA, "360.004", ("0", "0", "360.00")),
        (SickDayKind.INDEMNIFIED, "360.00", ("150.00", "210.00", "0")),
        (SickDayKind.INDEMNIFIED, "299.99", ("150.00", "150.00", "0")),
        (SickDayKind.BEYOND_COMPORTO, "360.00", ("150.00", "0", "0")),
    ],
)
def test_the_worker_receives_no_less_than_the_treatment(
    kind: SickDayKind, treatment: str, paid: tuple[str, str, str]
) -> None:
    """300.00 of pay in full, INPS 50% of it: the larger pay less the INPS."""
    segment = replace(_segment(4, 10, kind), inps_rate=Decimal("0.5"))
    rules = (_rules(net_basis=False), SicknessTerms())

    assert _segment_pay(
        segment, Decimal("300.00"), rules, excluded=False, treatment=Decimal(treatment)
    ) == tuple(map(Decimal, paid))
