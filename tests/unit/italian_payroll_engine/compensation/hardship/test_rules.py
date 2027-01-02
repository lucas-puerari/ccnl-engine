"""Direct checks of hardship shares and the hourly base they multiply."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.hardship.inputs import HardshipWorkEvent
from italian_payroll_engine.compensation.hardship.rules import (
    hardship_base,
    hardship_parts,
)
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.compensation.hardship.models import HardshipAllowances

_WATER = "lavori_in_acqua"
_RAIN = "pioggia_neve"
_HAMMER = "martelli_pneumatici"
_GALLERY = "galleria_fronte"
_MAINTENANCE = "galleria_manutenzione"
_DIVE = "palombaro"
_MISSING_DIVE_FACTS = (
    "a day of dives is paid whole or half by its dives and their hours"
)


def _event(
    *conditions: str,
    local_rates: Mapping[str, Decimal] | None = None,
    dives: int | None = None,
    dive_hours: Decimal | None = None,
) -> HardshipWorkEvent:
    return HardshipWorkEvent(
        date(2026, 3, 10),
        Decimal(8),
        conditions,
        local_rates={} if local_rates is None else local_rates,
        dives=dives,
        dive_hours=dive_hours,
    )


def _series(value: str) -> TimeSeries:
    period = ValidityPeriod(
        valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(value)
    )
    return TimeSeries(periods=(period,))


@pytest.fixture
def rules() -> HardshipAllowances:
    """Return the bundled trade's hardship schedule.

    Returns:
        The rules attached to hourly pay.
    """
    hourly = load_ccnl("edilizia-ance").parameters.hourly_pay
    assert hourly is not None
    assert hourly.hardship is not None
    return hourly.hardship


@pytest.mark.parametrize(
    ("event", "province", "expected"),
    [
        (
            _event(_RAIN, _HAMMER, _WATER),
            "IT-MI",
            [(_WATER, ".16", "8"), (_RAIN, ".04", "8")],
        ),
        (_event(_WATER, _RAIN), "IT-GE", [(_WATER, ".28", "8"), (_RAIN, ".05", "8")]),
        (_event(_RAIN), "IT-MI", [(_RAIN, ".04", "8")]),
        (_event("pulizia_stampi"), None, [("pulizia_stampi", ".10", "8")]),
        (
            _event(_GALLERY, local_rates={_GALLERY: Decimal(".46")}),
            None,
            [(_GALLERY, ".46", "8")],
        ),
        (
            _event(_WATER, _MAINTENANCE, local_rates={_MAINTENANCE: Decimal(".16")}),
            "IT-MI",
            [(_MAINTENANCE, ".16", "8")],
        ),
        (
            _event(_MAINTENANCE, _WATER, local_rates={_MAINTENANCE: Decimal(".15")}),
            "IT-MI",
            [(_WATER, ".16", "8")],
        ),
        (_event(_DIVE, dives=1, dive_hours=Decimal("1.49")), None, [(_DIVE, "1", "5")]),
        (_event(_DIVE, dives=1, dive_hours=Decimal("1.5")), None, [(_DIVE, "1", "10")]),
        (_event(_DIVE, dives=2, dive_hours=Decimal(1)), None, [(_DIVE, "1", "10")]),
    ],
)
def test_shares(
    rules: HardshipAllowances,
    event: HardshipWorkEvent,
    province: str | None,
    expected: list[tuple[str, str, str]],
) -> None:
    """A 10-hour day pays 5 for one short dive; the other blocks stay at 8."""
    schedule = rules.model_copy(update={"day_hours": Decimal(10)})
    actual = hardship_parts(schedule, event, province)
    assert [(part.item.code, part.rate, part.hours) for part in actual] == [
        (condition, Decimal(rate), Decimal(hours))
        for condition, rate, hours in expected
    ]


@pytest.mark.parametrize(
    ("event", "province", "error", "field", "message"),
    [
        (
            _event("not_listed"),
            "IT-MI",
            InvalidInputError,
            "HardshipWorkEvent.conditions",
            "the CCNL has no hardship condition 'not_listed'",
        ),
        (
            _event(_DIVE, _RAIN, dives=1, dive_hours=Decimal(2)),
            "IT-MI",
            InvalidInputError,
            "HardshipWorkEvent.conditions",
            "a day of dives is an event with that condition alone",
        ),
        (
            _event(_WATER, local_rates={_WATER: Decimal(".16")}),
            "IT-MI",
            InvalidInputError,
            "HardshipWorkEvent.local_rates",
            "lavori_in_acqua has the rate of the CCNL: state no local rate for it",
        ),
        (
            _event(_GALLERY, local_rates={_GALLERY: Decimal(".47")}),
            None,
            InvalidInputError,
            "HardshipWorkEvent.local_rates",
            "the rate of galleria_fronte is at most 0.46",
        ),
        (
            _event(_GALLERY),
            None,
            MissingRequiredFactError,
            None,
            "the territorial organisations set the rate of galleria_fronte",
        ),
        (
            _event(_WATER),
            None,
            MissingRequiredFactError,
            None,
            (
                "lavori_in_acqua is paid 0.16 or, in the provinces in "
                "situazione extra, 0.28: the work province is unknown"
            ),
        ),
        pytest.param(
            _event(_DIVE),
            None,
            MissingRequiredFactError,
            None,
            _MISSING_DIVE_FACTS,
            id="neither-dive-fact-stated",
        ),
        pytest.param(
            _event(_DIVE, dives=1),
            None,
            MissingRequiredFactError,
            None,
            _MISSING_DIVE_FACTS,
            id="missing-dive-duration",
        ),
        pytest.param(
            _event(_DIVE, dive_hours=Decimal(1)),
            None,
            MissingRequiredFactError,
            None,
            _MISSING_DIVE_FACTS,
            id="missing-dive-count",
        ),
    ],
)
def test_shares_reject_invalid_conditions_and_missing_facts(
    rules: HardshipAllowances,
    event: HardshipWorkEvent,
    province: str | None,
    error: type[InvalidInputError | MissingRequiredFactError],
    field: str | None,
    message: str,
) -> None:
    """Report the reason for rejection, including when only one dive fact is missing."""
    with pytest.raises(error) as caught:
        hardship_parts(rules, event, province)
    assert str(caught.value) == message
    assert caught.value.feature == "hardship_allowance"
    if isinstance(caught.value, InvalidInputError):
        assert (caught.value.code, caught.value.field) == ("invalid_input", field)
    else:
        assert caught.value.code == "missing_required_fact"
        assert caught.value.remediation is not None


@pytest.mark.parametrize(
    ("day", "include_individual", "expected"),
    [(date(2026, 1, 31), False, "12.775"), (date(2026, 2, 1), True, "13.825")],
)
def test_hourly_base(
    rules: HardshipAllowances, day: date, *, include_individual: bool, expected: str
) -> None:
    """(1200 + 25 [+ 80])/100 plus .525 in January or .775 in February."""
    january, february = date(2026, 1, 1), date(2026, 2, 1)
    hourly = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=january, valid_until=february, value=Decimal(".525")
            ),
            ValidityPeriod(
                valid_from=february, valid_until=None, value=Decimal(".775")
            ),
        )
    )
    named = Allowance(
        code="named", description="Named monthly value", monthly=_series("25")
    )
    territorial = Allowance(
        code="territorial",
        description="Named hourly value",
        monthly=_series("0"),
        hourly=hourly,
    )
    individual = Allowance(
        code="personal",
        description="Personal value",
        monthly=_series("80"),
        individual=True,
    )
    other = Allowance(code="other", description="Excluded value", monthly=_series("40"))
    other_hourly = Allowance(
        code="other_hourly",
        description="Excluded hourly value",
        monthly=_series("0"),
        hourly=_series("10"),
    )
    chain = MonthlyPayChain(
        Decimal(1200),
        Decimal(50),
        (
            (named, Decimal(25)),
            (territorial, Decimal(0)),
            (individual, Decimal(80)),
            (other, Decimal(40)),
            (other_hourly, Decimal(0)),
        ),
    )
    schedule = rules.model_copy(
        update={
            "base_allowances": ("named", "territorial"),
            "include_individual": include_individual,
        }
    )
    assert hardship_base(schedule, chain, Decimal(100), day) == Decimal(expected)
