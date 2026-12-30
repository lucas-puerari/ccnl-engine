"""The sick days of a month count at most one monthly pay, rounded once.

A monthly pay of 2211.43 EUR divided by 26 days: 9 days are worth
2211.43 x 9 / 26 = 765.495, 765.50 rounded half up; 17 days 2211.43 x 17 /
26 = 1445.935, 1445.94.  Rounded apart they deduct 2211.44, one cent more
than the month; rounded once on the 26 days counted, the second band is
worth 2211.43 - 765.50 = 1445.93.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.handlers import (
    EpisodePay,
    _grossed,
    _segment_pay,
)
from italian_payroll_engine.sickness.pay.month.rules import month_quota, within_month
from italian_payroll_engine.sickness.term.rules import SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules

_CHAIN = MonthlyPayChain(base=Decimal("2211.43"), seniority=Decimal(0), allowances=())
_DIVISOR = Decimal(26)


def _segment(first: int, last: int, kind: SickDayKind) -> SickDaySegment:
    return SickDaySegment(
        first=date(2026, 7, first),
        last=date(2026, 7, last),
        first_index=first,
        kind=kind,
        inps_rate=Decimal(0),
        worker_rate=Decimal(1),
    )


def test_bands_rounded_apart_exceed_the_month() -> None:
    """9 and 17 days of 26, each rounded half up, add up to 2211.44."""
    nine = month_quota(_CHAIN, Decimal(9), _DIVISOR)
    seventeen = month_quota(_CHAIN, Decimal(17), _DIVISOR)
    assert (nine, seventeen) == (Decimal("765.50"), Decimal("1445.94"))
    assert nine + seventeen == Decimal("2211.44")


def test_bands_rounded_once_add_up_to_the_month() -> None:
    """The 17 days are the 26 counted less the 9 before: 1445.93."""
    nine = month_quota(_CHAIN, Decimal(9), _DIVISOR)
    month = month_quota(_CHAIN, _DIVISOR, _DIVISOR)
    assert month == Decimal("2211.43")
    assert month - nine == Decimal("1445.93")


@pytest.mark.parametrize(
    ("units", "counted", "kept"),
    [
        # 13 days already counted by an earlier episode leave 13 of 26.
        ((3, 11), 13, (3, 10)),
        # Days past the comporto are deducted too: they spend the month.
        ((9, 17), 20, (6, 0)),
        ((5, 4, 18), 10, (5, 4, 7)),
    ],
)
def test_units_past_the_month_are_dropped(
    units: tuple[int, ...], counted: int, kept: tuple[int, ...]
) -> None:
    """The units of a month never pass its divisor, in day order."""
    assert within_month(
        tuple(map(Decimal, units)), Decimal(counted), _DIVISOR
    ) == tuple(map(Decimal, kept))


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


def test_the_quota_adds_the_seniority_to_the_base() -> None:
    """13 of 26 days of 2000.00 base and 100.00 seniority: 1000.00 + 50.00."""
    chain = MonthlyPayChain(
        base=Decimal("2000.00"), seniority=Decimal("100.00"), allowances=()
    )
    assert month_quota(chain, Decimal(13), _DIVISOR) == Decimal("1050.00")


def test_the_units_of_a_kind_sum_its_segments_only() -> None:
    """Carenza and the two indemnified segments are counted apart."""
    pay = EpisodePay(
        segments=(
            _segment(1, 3, SickDayKind.CARENZA),
            _segment(4, 20, SickDayKind.INDEMNIFIED),
            _segment(21, 25, SickDayKind.INDEMNIFIED),
        ),
        units=(Decimal(3), Decimal(14), Decimal(5)),
    )
    assert pay.units_of(SickDayKind.CARENZA) == Decimal(3)
    assert pay.units_of(SickDayKind.INDEMNIFIED) == Decimal(19)
    none = pay.units_of(SickDayKind.BEYOND_COMPORTO)
    assert (none, type(none)) == (Decimal(0), Decimal)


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
