"""Which days of a trasferta are paid and what of them enters the TFR base."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.rules import capped, tfr_part
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_DAY = date(2026, 3, 10)
_RATE = Decimal(50)


def _event(**facts: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 5,
        "outside_municipality": True,
        "meals_lodging": "none",
        **facts,
    }
    return TravelAllowanceEvent(**fields)  # type: ignore[arg-type]


def _rules(ccnl_id: str) -> CcnlTravelAllowance:
    return present(present(load_ccnl(ccnl_id).work_rules).travel_allowance)


def _agreed(ccnl_id: str, level: str, role: str | None = None) -> TravelTerms:
    return TravelTerms(
        _rules(ccnl_id),
        ccnl_id,
        roles=frozenset({role} if role else ()),
        hourly=HourlyTerms(level_code=level),
    )


@pytest.mark.parametrize(
    ("ccnl_id", "level", "role", "gross", "taxable", "part"),
    [
        pytest.param(
            "commercio-confcommercio",
            "OV1",
            None,
            "100",
            "53.52",
            ("above_exempt", "53.52"),
            id="taxable-larger",
        ),
        pytest.param(
            "commercio-confcommercio",
            "OV1",
            None,
            "80",
            "33.52",
            ("agreed_share", "40.00"),
            id="share-larger",
        ),
        pytest.param(
            "chimica-farmaceutica-federchimica",
            "E4",
            "operatore_vendita",
            "100",
            "53.52",
            ("agreed_share", "50.00"),
            id="trasferta-out-of-the-tfr",
        ),
    ],
)
def test_the_tfr_part_of_an_agreed_diaria(
    ccnl_id: str,
    level: str,
    role: str | None,
    gross: str,
    taxable: str,
    part: tuple[str, str],
) -> None:
    """A day over the 46.48 cap: half is pay, the taxable part counts when larger."""
    terms = _agreed(ccnl_id, level, role)

    assert tfr_part(_event(days=1), terms, Decimal(gross), Decimal(taxable)) == (
        part[0],
        Decimal(part[1]),
    )


def test_a_ccnl_that_puts_the_travel_hours_in_the_tfr() -> None:
    """3.00 of travel hours a day for 5 days, whatever the allowance."""
    rules = _rules("laterizi-industria-f021").model_copy(
        update={"tfr_base": "travel_hours"}
    )
    terms = TravelTerms(rules, "x")

    assert tfr_part(_event(), terms, Decimal(100), Decimal(80), Decimal(3)) == (
        "travel_hours",
        Decimal("15.00"),
    )


def _sick(before: int, days: int) -> TravelAllowanceEvent:
    return _event(sick_days_before=before, sick_days=days)


def _mechanics() -> TravelTerms:
    return TravelTerms(_rules("metalmeccanico-federmeccanica"), "x")


def test_days_of_illness_within_the_ten_are_paid() -> None:
    """Two days of illness, none before."""
    event = _sick(0, 2)
    paid, daily = capped(event, _mechanics(), _RATE)

    assert paid == event
    assert daily == _RATE


def test_the_eleventh_day_of_illness_is_not_paid() -> None:
    """Nine paid before and two now: one of the two is past the ten."""
    paid, daily = capped(_sick(9, 2), _mechanics(), _RATE)

    assert (paid.days, paid.sick_days, daily) == (4, 1, _RATE)


def test_days_that_exactly_fill_the_month_are_left_as_they_are() -> None:
    """Ten days under a cap of ten: the event is not touched."""
    ccnl_id = "comunicazione-artigianato-confartigianato"
    event = _event(days=10)
    paid, daily = capped(event, TravelTerms(_rules(ccnl_id), ccnl_id), _RATE)

    assert paid is event
    assert daily == _RATE


def test_a_missing_fact_of_the_employer_names_the_day_of_the_event() -> None:
    """A CCNL with a legacy section needs to know whether the employer is one."""
    rules = cast("CcnlTravelAllowance", SimpleNamespace(legacy_section=object()))

    with pytest.raises(MissingRuleError) as error:
        capped(_event(), TravelTerms(rules, "x"), _RATE)

    assert error.value.as_of == _DAY
