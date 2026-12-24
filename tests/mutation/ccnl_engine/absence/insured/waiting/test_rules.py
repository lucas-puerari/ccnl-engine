"""The waiting days of an injury day by day, and the pay they are shares of."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from ccnl_engine.absence.insured.injury_models import InjuryRules
from ccnl_engine.absence.insured.rules import MonthPay
from ccnl_engine.absence.insured.waiting.rules import on_injury_base, waiting_pay
from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.compensation.models import Allowance
from ccnl_engine.sickness.term.rules import DailyQuota

_INJURED = date(2026, 3, 9)
_SPAN = date(2026, 3, 10), date(2026, 3, 12)
_LAW = Decimal("0.60")


def _pay() -> MonthPay:
    """Return a month of 2200, 1650 of minimum: 100 a day over 22.

    Returns:
        The pay of the month.
    """
    epa = Allowance.model_validate({
        "code": "EPA",
        "description": "epa",
        "monthly": {
            "periods": [
                {"valid_from": "2020-01-01", "valid_until": None, "value": "550.00"}
            ]
        },
    })
    chain = MonthlyPayChain(
        base=Decimal(1650), seniority=Decimal(0), allowances=((epa, Decimal(550)),)
    )
    quota = DailyQuota(DailyDivisorMethod.BY_22, Decimal(22), rest_day=6)
    return MonthPay(chain, quota, 2, Decimal(0))


def _rules(**fields: object) -> InjuryRules:
    work = load_ccnl("logistica-trasporto-confetra").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    provenance = work.insured_absence.injury.provenance
    return InjuryRules.model_validate({"provenance": provenance, **fields})


def _paid(rules: InjuryRules | None, *, first: int = 0) -> Decimal:
    span = _SPAN[0].replace(day=10 + first), _SPAN[1]
    return waiting_pay(rules, _LAW, _pay(), _INJURED, span)


@pytest.mark.parametrize(
    ("rules", "paid"),
    [
        (None, "180"),
        (_rules(), "180"),
        (_rules(carenza_rate="0.50"), "180"),
        (_rules(carenza_rate="0.80"), "240"),
        (_rules(waiting_shares=("1", "0.90", "0.80")), "270"),
        (_rules(waiting_shares=("1", "0.90")), "280"),
        (_rules(waiting_shares=("1", "0.50")), "220"),
    ],
    ids=["law", "silent", "below", "flat", "by-day", "last-holds", "law-floor"],
)
def test_the_waiting_days(rules: InjuryRules | None, paid: str) -> None:
    """Three days of 100, never under the 60% of the law."""
    assert _paid(rules) == Decimal(paid)


def test_the_day_is_counted_from_the_injury() -> None:
    """A month that opens on the second waiting day starts from its share."""
    assert _paid(_rules(waiting_shares=("1", "0.90", "0.80")), first=1) == Decimal(170)


def test_a_month_past_the_waiting_days_pays_none() -> None:
    """The span is reversed."""
    assert _paid(_rules(waiting_shares=("1",)), first=3) == Decimal(0)
    assert _paid(None, first=3) == Decimal(0)


def test_the_shares_are_of_the_normal_pay() -> None:
    """1650 of 2200: 75% of each share and band."""
    bands = [{"day_from": 1, "rate": "0.80"}, {"day_from": 5, "rate": "1"}]
    rules = _rules(
        normal_pay=True, waiting_shares=("1", "0.80"), integration_bands=bands
    )
    lowered = on_injury_base(rules, _pay())

    assert lowered.waiting_shares == (Decimal("0.75"), Decimal("0.60"))
    assert [b.rate for b in lowered.integration_bands] == [
        Decimal("0.60"),
        Decimal("0.75"),
    ]
    assert on_injury_base(rules, None) is rules
    whole = _rules(waiting_shares=("1",))
    assert on_injury_base(whole, _pay()) is whole


@pytest.mark.parametrize(
    ("bands", "lowered"),
    [
        pytest.param(
            [(1, "0.80"), (40, "1")], [(1, "0.80"), (11, "0.60"), (40, "0.75")], id="in"
        ),
        pytest.param(
            [(1, "1"), (10, "0.80"), (11, "1")],
            [(1, "1"), (10, "0.80"), (11, "0.75")],
            id="a-band-the-day-after",
        ),
        pytest.param([(12, "1")], [(12, "0.75")], id="later"),
        pytest.param([], [], id="none"),
    ],
)
def test_an_element_left_out_after_ten_days(
    bands: list[tuple[int, str]], lowered: list[tuple[int, str]]
) -> None:
    """The EPA is 550 of 2200: 75% of each band from the eleventh day."""
    rules = _rules(
        excluded=("EPA",),
        excluded_after_days=10,
        carenza_rate="1",
        integration_bands=[{"day_from": d, "rate": r} for d, r in bands],
    )
    found = on_injury_base(rules, _pay())

    assert found.carenza_rate == Decimal(1)
    assert [(b.day_from, b.rate) for b in found.integration_bands] == [
        (d, Decimal(r)) for d, r in lowered
    ]


def test_a_band_by_month_is_after_the_days() -> None:
    """A month is longer than the ten days: both bands are lowered."""
    bands = [{"day_from": 11, "rate": "1"}, {"month_from": 2, "rate": "0.80"}]
    rules = _rules(excluded=("EPA",), excluded_after_days=10, integration_bands=bands)
    found = on_injury_base(rules, _pay()).integration_bands

    assert [(b.day_from, b.month_from, b.rate) for b in found] == [
        (11, None, Decimal("0.75")),
        (None, 2, Decimal("0.60")),
    ]


def test_one_rule_for_the_waiting_days() -> None:
    """A flat rate and the shares by day exclude each other."""
    with pytest.raises(ValidationError, match="not both"):
        _rules(carenza_rate="1", waiting_shares=("1",))
