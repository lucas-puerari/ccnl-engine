"""The place of overtime and premiums in the TFR base, rule by rule.

Each share is of 100.00.  The CCNL of the cases is Turismo Federalberghi,
whose rule and bands the tests replace.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import cache

import pytest

from italian_payroll_engine.agreement.models import CCNL  # noqa: TC001
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands
from italian_payroll_engine.working_time.services import resolve_work_event
from italian_payroll_engine.working_time.tfr.models import (
    SupplementTfr,
    SupplementTfrRule,
)
from italian_payroll_engine.working_time.tfr.policies import stated_band
from italian_payroll_engine.working_time.tfr.rules import (
    SUPPLEMENT_REGULARITY_UNSTATED,
    SUPPLEMENT_TFR_NOT_READ,
    TfrShare,
    ordinary_pay,
    tfr_notices,
    tfr_share,
)

_DAY = date(2026, 9, 7)
_100 = Decimal("100.00")
_IN = TfrShare(included=_100)
_OUT = TfrShare()
_NOT_READ = TfrShare(not_read=_100)
_UNSTATED = TfrShare(unstated=_100)
_INCLUDED = SupplementTfr.INCLUDED
_EXCLUDED = SupplementTfr.EXCLUDED
_IF_REGULAR = SupplementTfr.IF_REGULAR


@cache
def _ccnl(overtime: SupplementTfr | None, premiums: SupplementTfr = _EXCLUDED) -> CCNL:
    ccnl = load_ccnl("turismo-federalberghi")
    rules = present(ccnl.work_rules)
    rule = None
    if overtime is not None:
        provenance = present(rules.supplement_tfr).provenance
        rule = SupplementTfrRule(
            overtime=overtime, premiums=premiums, provenance=provenance
        )
    return ccnl.model_copy(
        update={"work_rules": rules.model_copy(update={"supplement_tfr": rule})}
    )


def _night(*, regular: bool | None = None) -> NightShiftEvent:
    return NightShiftEvent(_DAY, _100, regular=regular)


def _overtime(
    kind: OvertimeKind = OvertimeKind.WEEKDAY, *, regular: bool | None = None
) -> OvertimeEvent:
    return OvertimeEvent(_DAY, Decimal(1), kind=kind, non_occasional=regular)


@pytest.mark.parametrize(
    ("event", "expected"),
    [
        pytest.param(_night(), _UNSTATED, id="night"),
        pytest.param(_night(regular=True), _IN, id="regular-night"),
        pytest.param(_night(regular=False), _OUT, id="occasional-night"),
        pytest.param(HolidayWorkEvent(_DAY, _100), _UNSTATED, id="holiday"),
        pytest.param(
            HolidayWorkEvent(_DAY, _100, regular=True), _IN, id="regular-holiday"
        ),
        pytest.param(ShiftWorkEvent(_DAY, _100), _IN, id="shift"),
        pytest.param(
            ShiftWorkEvent(_DAY, _100, regular=False), _OUT, id="occasional-shift"
        ),
    ],
)
def test_a_silent_ccnl_takes_the_regular_premiums(
    event: NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent, expected: TfrShare
) -> None:
    """Art. 2120 c. 2 c.c.: in "a titolo non occasionale"; a rota is regular."""
    assert tfr_share(_ccnl(_EXCLUDED, _IF_REGULAR), event, _100, None) == expected


@pytest.mark.parametrize("kind", list(OvertimeKind))
def test_the_hours_within_the_normal_week_follow_the_premiums(
    kind: OvertimeKind,
) -> None:
    """Supplementary, elastic, moved, multi-week, union hours are not overtime."""
    normal = (
        "supplementare",
        "elastica",
        "plurisettimanale",
        "assemblea",
        "formazione",
        "ore_spostate",
    )
    within = kind.value.startswith(normal)
    found = tfr_share(_ccnl(_EXCLUDED, _INCLUDED), _overtime(kind), _100, None)
    assert found == (_IN if within else _OUT)


def test_the_overtime_follows_its_own_value() -> None:
    """In when regular, out with a notice when the event does not say."""
    ccnl = _ccnl(_IF_REGULAR)
    assert tfr_share(ccnl, _overtime(regular=True), _100, None) == _IN
    assert tfr_share(ccnl, _overtime(), _100, None) == _UNSTATED
    assert tfr_share(ccnl, _night(), _100, None) == _OUT


def test_the_band_prevails_over_the_rule() -> None:
    """Terme art. 43: a closed list with one premium in it."""
    ccnl = _ccnl(_EXCLUDED)
    assert tfr_share(ccnl, _night(), _100, None) == _OUT
    assert tfr_share(ccnl, _night(regular=False), _100, _INCLUDED) == _IN
    assert tfr_share(_ccnl(_INCLUDED, _INCLUDED), _night(), _100, _EXCLUDED) == _OUT


def test_a_clause_not_read_leaves_the_pay_out() -> None:
    """Regular or not, the pay stays out and is reported; no CCNL, nothing."""
    for event in (_night(regular=True), _overtime()):
        assert tfr_share(_ccnl(None), event, _100, None) == _NOT_READ
        assert tfr_share(None, event, _100, None) == _OUT


def test_the_overtime_with_a_tfr_rate_of_its_own_is_not_reported() -> None:
    """Operai agricoli art. 58: 10% on those hours, computed apart."""
    agreement = load_ccnl("operai-agricoli-florovivaisti")
    plain = agreement.model_copy(
        update={
            "work_rules": present(agreement.work_rules).model_copy(
                update={"supplement_tfr": None}
            )
        }
    )
    rule = present(plain.parameters.fixed_term_pay)
    paid = plain.model_copy(
        update={
            "parameters": plain.parameters.model_copy(
                update={"hourly_pay": rule.hourly_pay}
            )
        }
    )
    assert tfr_share(paid, _overtime(), _100, None) == _OUT
    assert tfr_share(paid, _night(), _100, None) == _NOT_READ
    assert tfr_share(plain, _overtime(), _100, None) == _NOT_READ


def test_the_shares_add_up() -> None:
    """Each amount is summed apart."""
    assert TfrShare(Decimal("200.00"), _100, _100) == _IN + _NOT_READ + _UNSTATED + _IN


def test_the_notices_give_the_amounts_and_block_nothing() -> None:
    """One notice for each reason, none without an amount left out."""
    not_read, unstated = tfr_notices(_NOT_READ + TfrShare(unstated=Decimal("7.50")))

    assert (not_read.code, unstated.code) == (
        SUPPLEMENT_TFR_NOT_READ,
        SUPPLEMENT_REGULARITY_UNSTATED,
    )
    assert "of 100.00 are" in not_read.message
    assert "of 7.50 are" in unstated.message
    for name in (
        "NightShiftEvent.regular",
        "HolidayWorkEvent.regular",
        "OvertimeEvent.non_occasional",
    ):
        assert name in unstated.message
    for notice in (not_read, unstated):
        assert not notice.blocks
        assert notice.fact is None
        assert notice.capability == "tfr"
        assert notice.status is CalculationStatus.FINAL
    assert tfr_notices(_IN) == ()


def test_the_band_of_an_amount_the_caller_states() -> None:
    """Art. 216 c. 2 has its value with the caller's amount too."""
    ccnl = load_ccnl("turismo-federalberghi")
    staff = HourlyTerms(ccnl=ccnl, roles=frozenset({"qualifica_notturna"}))
    other = HourlyTerms(ccnl=ccnl, roles=frozenset())

    named, general = stated_band(_night(), staff), stated_band(_night(), other)
    assert named is not None
    assert named.tfr is _INCLUDED
    assert general is not None
    assert general.tfr is None
    assert stated_band(_night(), HourlyTerms(ccnl=ccnl)) is None
    assert stated_band(ShiftWorkEvent(_DAY, _100), staff) is None
    day_shift = ShiftWorkEvent(_DAY, _100, kind=ShiftKind.DAY)
    assert stated_band(day_shift, staff) is None
    found = resolve_work_event(_night(), CCNLOvertimeBands(), staff)
    assert found.tfr == _IN


def _two_parts(
    hours: SupplementTfr | None, premiums: SupplementTfr = _EXCLUDED
) -> CCNL:
    """Return the CCNL with a value of its own for the ordinary hour.

    Returns:
        The CCNL, its overtime out of the base.
    """
    ccnl = _ccnl(_EXCLUDED, premiums)
    work = present(ccnl.work_rules)
    rule = present(work.supplement_tfr).model_copy(update={"ordinary_hours": hours})
    return ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"supplement_tfr": rule})}
    )


@pytest.mark.parametrize(
    ("hours", "premiums", "expected"),
    [
        (_INCLUDED, _EXCLUDED, TfrShare(included=Decimal(80))),
        (_INCLUDED, _INCLUDED, _IN),
        (_EXCLUDED, _INCLUDED, TfrShare(included=Decimal(20))),
        (_IF_REGULAR, _EXCLUDED, TfrShare(unstated=Decimal(80))),
        (None, _EXCLUDED, _OUT),
        (None, _INCLUDED, _IN),
    ],
)
def test_the_ordinary_hour_and_its_premium_are_told_apart(
    hours: SupplementTfr | None, premiums: SupplementTfr, expected: TfrShare
) -> None:
    """Sanità privata arts. 22 and 73: 80.00 of hours and 20.00 of premium."""
    event = _overtime(OvertimeKind.SUPPLEMENTARY)
    ccnl = _two_parts(hours, premiums)
    assert tfr_share(ccnl, event, _100, None, Decimal(80)) == expected


def test_only_the_hours_within_the_normal_week_have_two_parts() -> None:
    """Overtime follows its value, a band its own, a premium alone the premiums."""
    ccnl = _two_parts(_INCLUDED)
    within = _overtime(OvertimeKind.SUPPLEMENTARY)
    assert tfr_share(ccnl, _overtime(), _100, None, Decimal(80)) == _OUT
    assert tfr_share(ccnl, within, _100, _EXCLUDED, Decimal(80)) == _OUT
    assert tfr_share(ccnl, within, _100, None) == _OUT
    assert tfr_share(_ccnl(None), within, _100, None, Decimal(80)) == _NOT_READ


@pytest.mark.parametrize(
    ("rate", "multiplier", "expected"),
    [
        ("11.561", "1.15", "34.68"),
        ("11.561", "1", "34.68"),
        ("11.561", "0.99", "0"),
        (None, "1.15", "0"),
        ("11.561", None, "0"),
    ],
)
def test_the_ordinary_pay_of_three_hours(
    rate: str | None, multiplier: str | None, expected: str
) -> None:
    """3 x 11.561 = 34.68 to the cent; nothing when the premium is paid alone."""
    event = OvertimeEvent(
        _DAY,
        Decimal(3),
        hourly_rate=None if rate is None else Decimal(rate),
        multiplier=None if multiplier is None else Decimal(multiplier),
    )
    assert ordinary_pay(event) == Decimal(expected)
