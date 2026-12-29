"""The TFR of the regular nights and holidays of a fixed-term farm worker.

Art. 58: 10% for the hours 'di lavoro non ordinario, svolto a titolo non
occasionale'.  Area 2 agricoli: 1,330.25 / 169 = 7.871302 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.fixed_term.rules import with_fixed_term_pay
from italian_payroll_engine.compensation.fixed_term.tfr.rules import non_ordinary_tfr
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import FixedTerm, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    AGRI,
    otd_run,
    posted,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

D = Decimal
_DAY = date(2026, 3, 10)


def _otd(ccnl_id: str = AGRI, **change: object) -> CCNL:
    own = with_fixed_term_pay(load_ccnl(ccnl_id), WorkerCategory.OPERAIO, FixedTerm())
    pay = own.parameters.fixed_term_pay
    assert pay is not None
    changed = own.parameters.model_copy(
        update={"fixed_term_pay": pay.model_copy(update=change)}
    )
    return own.model_copy(update={"parameters": changed})


def _more(*events: object, ccnl: CCNL | None = None, level: str = "Area2") -> Decimal:
    own = ccnl or _otd()
    return non_ordinary_tfr(own, own.level_by_code(level), events, _DAY)


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        (NightShiftEvent(_DAY, hours=D(40), regular=True), "4.31"),
        (NightShiftEvent(_DAY, hours=D(40), regular=False), "0"),
        (NightShiftEvent(_DAY, hours=D(40)), "0"),
        (HolidayWorkEvent(_DAY, hours=D(8), regular=True), "0.86"),
        (HolidayWorkEvent(_DAY, hours=D(8)), "0"),
        (ShiftWorkEvent(_DAY, hours=D(40), kind=ShiftKind.NIGHT), "4.31"),
        (ShiftWorkEvent(_DAY, hours=D(40), kind=ShiftKind.NIGHT, regular=True), "4.31"),
        (ShiftWorkEvent(_DAY, hours=D(40), kind=ShiftKind.NIGHT, regular=False), "0"),
        (ShiftWorkEvent(_DAY, hours=D(40), kind=ShiftKind.DAY), "0"),
        (OvertimeEvent(_DAY, D(40), non_occasional=True), "0"),
        (object(), "0"),
    ],
)
def test_the_hours_that_are_not_occasional(event: object, amount: str) -> None:
    """1.37% more on a regular night or holiday; the overtime has its 10% apart."""
    assert _more(event) == D(amount)


def test_the_hours_add_up() -> None:
    """48 hours: 7.871302 x 48 x 1.37% = 5.18."""
    night = NightShiftEvent(_DAY, hours=D(40), regular=True)
    holiday = HolidayWorkEvent(_DAY, hours=D(8), regular=True)
    assert _more(night, holiday) == D("5.18")


def test_regular_work_states_its_hours() -> None:
    """The rate is on the hours; a shift that does not say so counts none."""
    with pytest.raises(InvalidInputError, match="stated for regular work") as error:
        _more(NightShiftEvent(_DAY, supplement_amount=D(30), regular=True))
    assert error.value.field == "NightShiftEvent.hours"
    assert error.value.feature == "tfr"


def test_whom_the_rate_does_not_cover() -> None:
    """A permanent worker, a CCNL without a rate, the cooperatives."""
    night = NightShiftEvent(_DAY, hours=D(40), regular=True)
    commercio = load_ccnl("commercio-confcommercio")
    assert _more(night, ccnl=load_ccnl(AGRI)) == 0
    assert _more(night, ccnl=commercio, level=commercio.levels[0].code) == 0
    assert _more(night, ccnl=_otd("cooperative-consorzi-agricoli"), level="5") == 0
    for off in (
        {"tfr_on_nights_and_holidays": False},
        {"overtime_tfr_rate": None},
        {"tfr_rate": None},
    ):
        assert _more(night, ccnl=_otd(**off)) == 0


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_the_tfr_of_a_month_with_regular_nights() -> None:
    """100 hours, 40 of them at night: 67.93 and 4.31 more."""
    night = NightShiftEvent(_DAY, hours=D(40), regular=True)
    assert posted(otd_run("100"))["tfr"] == D("67.93")
    assert posted(otd_run("100", night))["tfr"] == D("72.24")
