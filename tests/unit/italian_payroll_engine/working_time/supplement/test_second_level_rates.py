"""Supplement rates of the employer's agreement, stated once.

Università ARAN art. 26 c. 6 leaves the night supplement to the integrative
agreement: an employer that states 3.00 an hour has 8 night hours priced at
24.00 without the event stating the amount.  A rate of the employer for a
work the CCNL prices replaces the CCNL band (Commercio night at 30%).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import SalaryGapKind
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.second_level.inputs import SecondLevelAgreement
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.supplement.employer.inputs import (
    RateUnit,
    SecondLevelRate,
    check_second_level_rates,
)
from italian_payroll_engine.working_time.supplement.employer.rules import (
    _series,
    with_second_level_rates,
)
from italian_payroll_engine.working_time.supplement.models import SupplementWork

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.working_time.supplement.models import SupplementBand

_DAY = date(2026, 3, 11)


def _rate(**changes: object) -> SecondLevelRate:
    fields: dict[str, object] = {
        "work": SupplementWork.NIGHT,
        "rate": Decimal(3),
        "unit": RateUnit.PER_HOUR,
        "agreement": SecondLevelAgreement.COMPANY,
        "valid_from": date(2026, 1, 1),
        **changes,
    }
    return SecondLevelRate(**fields)  # type: ignore[arg-type]


def test_only_the_bands_of_the_work_are_replaced() -> None:
    """A whole month of the rate leaves one night band; the others stay as they are."""
    before = load_ccnl("commercio-confcommercio")
    after = with_second_level_rates(before, "4", (_rate(),), _DAY)

    def bands(ccnl: CCNL, *, night: bool) -> list[SupplementBand]:
        rules = ccnl.work_rules
        assert rules is not None
        assert rules.time_supplements is not None
        return [
            b
            for b in rules.time_supplements.supplement_bands
            if (b.work is SupplementWork.NIGHT) is night
        ]

    assert bands(after, night=False) == bands(before, night=False)
    assert [b.code for b in bands(after, night=True)] == ["EMPLOYER_NIGHT"]


def test_a_shift_rate_is_paid_by_the_turn() -> None:
    """The unit names how the band is paid."""
    rate = _rate(unit=RateUnit.PER_SHIFT, work=SupplementWork.NIGHT_SHIFT)
    assert rate.unit is RateUnit.PER_SHIFT
    assert rate.applies_to("4", _DAY)


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"rate": Decimal(0)}, "rate"),
        ({"valid_until": date(2025, 12, 31)}, "valid_until"),
        ({"levels": "4"}, "levels"),
        ({"levels": ("",)}, "levels"),
        ({"work": "lunch"}, "work"),
        ({"hours_paid_apart": "no"}, "hours_paid_apart"),
    ],
)
def test_invalid_rates_are_rejected(changes: dict[str, object], field: str) -> None:
    """Each field is checked."""
    with pytest.raises(InvalidInputError, match=field):
        _rate(**changes)


def test_two_rates_of_the_same_work_are_rejected() -> None:
    """One rate for a work, its levels and its start."""
    with pytest.raises(InvalidInputError, match="same work"):
        check_second_level_rates((_rate(), _rate()), "rates")
    with pytest.raises(InvalidInputError, match="SecondLevelRate"):
        check_second_level_rates("rate", "rates")
    with pytest.raises(InvalidInputError):
        check_second_level_rates(("rate",), "rates")
    assert check_second_level_rates([_rate()], "rates") == (_rate(),)


@pytest.mark.parametrize(
    ("unit", "amount", "hours_paid_apart", "per_shift", "fixed_per_hour"),
    [
        (RateUnit.PER_SHIFT, Decimal(3), False, True, False),
        (RateUnit.PER_HOUR, Decimal(3), True, False, True),
        (RateUnit.PERCENTAGE, Decimal("0.15"), False, False, False),
    ],
)
def test_the_band_of_the_employer_cites_its_agreement_and_unit(
    unit: RateUnit,
    amount: Decimal,
    hours_paid_apart: bool,
    per_shift: bool,
    fixed_per_hour: bool,
) -> None:
    """A territorial agreement can pay by the turn, hour, or percentage."""
    rate = _rate(
        unit=unit,
        rate=amount,
        agreement=SecondLevelAgreement.TERRITORIAL,
        hours_paid_apart=hours_paid_apart,
    )

    ccnl = with_second_level_rates(
        load_ccnl("commercio-confcommercio"), "4", (rate,), _DAY
    )

    rules = ccnl.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    (band,) = (
        b
        for b in rules.time_supplements.supplement_bands
        if b.work is SupplementWork.NIGHT
    )
    if unit is RateUnit.PER_SHIFT:
        assert (band.per_shift, band.fixed_per_hour) == (True, False)
    else:
        assert (band.per_shift, band.fixed_per_hour) == (per_shift, fixed_per_hour)
    assert band.hours_paid_apart is hours_paid_apart
    location = band.provenance.location
    assert location is not None
    assert location.section == "territorial agreement"
    assert "employer" in (band.provenance.transformation or "")


def test_a_rate_with_an_end_is_not_applicable_after_it() -> None:
    """3.00 to 30 June 2026 included; from 1 July the series has no value."""
    rate = _rate(valid_until=date(2026, 6, 30))

    first, second = _series(rate).periods

    assert (first.valid_from, first.valid_until, first.value) == (
        date(2026, 1, 1),
        date(2026, 7, 1),
        Decimal(3),
    )
    assert (second.valid_from, second.valid_until, second.value) == (
        date(2026, 7, 1),
        None,
        None,
    )
    assert second.gap_kind is SalaryGapKind.NOT_APPLICABLE


def test_an_open_rate_has_one_period() -> None:
    """Nothing ends it."""
    (period,) = _series(_rate()).periods

    assert (period.valid_until, period.value) == (None, Decimal(3))
