"""Hand oracle: the share of a pay element a dual apprentice is paid.

Edilizia ANCE operai, track diploma_ifts, first semester (65%), training
at the employer 10% of the work pay, 40 school, 20 training and 100 work
hours (160):

- a listed element: (100 x 0.65 + 20 x 0.065) / 160 = 66.3 / 160 = 0.414375;
- a presence element (mensa, trasporto): (100 + 20) / 160 = 0.75;
- an element in neither list: 0.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.apprenticeship.dual.models import DualTrack
from italian_payroll_engine.apprenticeship.dual.share.rules import (
    element_share,
    weighed,
    weighed_allowance,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.employment.apprentice.inputs import DualHours

_TRACK = next(
    t
    for t in load_ccnl("edilizia-ance").dual_apprenticeship
    if t.name == "diploma_ifts"
)
_PERIOD = _TRACK.periods[0]
_HOURS = DualHours(Decimal(40), Decimal(20), Decimal(100))
_LISTED = Decimal("0.414375")
_JANUARY = date(2026, 1, 1)
_MARCH = date(2026, 3, 1)


def _share(code: str, track: DualTrack = _TRACK) -> Decimal:
    return element_share(code, track, _PERIOD, _HOURS)


@pytest.mark.parametrize(
    ("code", "share"),
    [
        ("base", _LISTED),
        ("its", _LISTED),
        ("evr", _LISTED),
        ("mensa", Decimal("0.75")),
        ("trasporto", Decimal("0.75")),
        ("premio_campagna", Decimal(0)),
    ],
)
def test_the_share_of_each_kind_of_element(code: str, share: Decimal) -> None:
    """Listed at the period rate, presence whole at the employer, else nothing."""
    assert _share(code) == share


def test_an_unlisted_track_pays_every_element() -> None:
    """No lists: every element at the rate of the period, 0.414375."""
    track = _TRACK.model_copy(
        update={
            "work_elements": None,
            "company_training_elements": None,
            "presence_elements": (),
        }
    )
    assert _share("premio_campagna", track) == _LISTED


def test_training_on_the_reference_pay_is_whole_ten_percent() -> None:
    """On the reference pay: (100 x 0.65 + 20 x 0.10) / 160 = 0.41875."""
    track = _TRACK.model_copy(update={"company_training_on": "reference"})
    assert _share("its", track) == Decimal("0.41875")


def test_an_element_paid_on_work_only() -> None:
    """Out of the training list: 100 x 0.65 / 160 = 0.40625."""
    track = _TRACK.model_copy(update={"company_training_elements": ("base",)})
    assert _share("its", track) == Decimal("0.40625")


def test_weighed_rounds_the_monthly_amount_to_the_cent() -> None:
    """1307.31 x 0.414375 = 541.7225... -> 541.72."""
    assert weighed(Decimal("1307.31"), "base", _TRACK, _PERIOD, _HOURS) == (
        Decimal("541.72")
    )


def _hourly(*periods: ValidityPeriod) -> Allowance:
    zero = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_JANUARY, valid_until=None, value=Decimal(0)),
        )
    )
    return Allowance(
        code="its",
        description="indennità territoriale di settore",
        monthly=zero,
        hourly=TimeSeries(periods=periods),
    )


def test_an_hourly_allowance_takes_the_share_on_its_rate() -> None:
    """ITS 1.35 an hour: 1.35 x 0.414375 = 0.55940625, unrounded; 0.00 monthly.

    A gap period stays a gap; 1.40 from March: 0.580125.
    """
    allowance = _hourly(
        ValidityPeriod(valid_from=_JANUARY, valid_until=_MARCH, value=Decimal("1.35")),
        ValidityPeriod(
            valid_from=_MARCH,
            valid_until=date(2026, 4, 1),
            gap_kind=SalaryGapKind.MISSING,
        ),
        ValidityPeriod(
            valid_from=date(2026, 4, 1), valid_until=None, value=Decimal("1.40")
        ),
    )
    paid, monthly = weighed_allowance(allowance, Decimal(0), _TRACK, _PERIOD, _HOURS)
    assert monthly == Decimal(0)
    assert paid.hourly is not None
    assert paid.hourly.value_at(_JANUARY) == Decimal("0.55940625")
    assert paid.hourly.periods[1].is_gap
    assert paid.hourly.value_at(date(2026, 4, 1)) == Decimal("0.580125")
    assert paid.monthly == allowance.monthly


def test_a_monthly_allowance_keeps_its_definition() -> None:
    """Premio 215.94 a month on presence: 161.955 -> 161.96, same allowance."""
    track = _TRACK.model_copy(update={"presence_elements": ("premio",)})
    allowance = Allowance(
        code="premio",
        description="premio",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=_JANUARY, valid_until=None, value=Decimal("215.94")
                ),
            )
        ),
    )
    paid, monthly = weighed_allowance(
        allowance, Decimal("215.94"), track, _PERIOD, _HOURS
    )
    assert paid is allowance
    assert monthly == Decimal("161.96")


@pytest.mark.parametrize("field", ["work_elements", "company_training_elements"])
def test_a_presence_element_is_in_no_other_list(field: str) -> None:
    """Mensa as a presence element and a weighed one: rejected."""
    data = _TRACK.model_dump()
    data[field] = (*(data[field] or ()), "mensa")
    with pytest.raises(ValidationError, match=r"lists \['mensa'\] as presence"):
        DualTrack.model_validate(data)


def test_presence_elements_with_open_lists_are_accepted() -> None:
    """No lists to clash with: the presence elements stand."""
    data = _TRACK.model_dump()
    data.update(work_elements=None, company_training_elements=None)
    assert DualTrack.model_validate(data).presence_elements == ("mensa", "trasporto")
