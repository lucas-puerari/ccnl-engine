"""Pubblici esercizi art. 114: the balneari reduction and the seasonal contracts.

Signed scan of 8 February 2018, p. 94: the reduction is 104 hours, "Per gli
Stabilimenti Balneari [...] 108 ore", the 32 hours of ex festività included
(ROL 72 or 76).  A worker hired after 1 January 2018 has the 32 hours for two
years, 36 (balneari 38) more after two years, the whole after four; c. 5
spares "i contratti a tempo determinato in aziende di stagione di cui
all'articolo 89 e [...] di cui all'articolo 90".

A full year of ROL: generalità 0, 36, 72 and balneari 0, 38, 76 at 0, 24 and
48 months of service; a seasonal or peak fixed term 72 or 76 from the hire.
"""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.fixed_term.inputs import FixedTerm, NaspiExclusion
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.leave.accrual.rules import AccrualFacts, MonthService, accrue_month
from ccnl_engine.leave.balance.models import LeaveAccount, LeaveBalance
from ccnl_engine.leave.types import LeaveBucket

_YEAR = 2026
_BALNEARI = "stabilimenti_balneari"


def _year_balance(
    bucket: LeaveBucket,
    *,
    hired_on: date | None,
    subsector: str | None = None,
    seasonal: bool | None = False,
) -> LeaveBalance:
    work = load_ccnl("pubblici-esercizi-fipe-angem").work_rules
    assert work is not None
    rules = work.leave_rules
    assert rules is not None
    account = LeaveAccount()
    for month in range(1, 13):
        days = calendar.monthrange(_YEAR, month)[1]
        account = accrue_month(
            account,
            rules,
            AccrualFacts(
                year=_YEAR,
                month=month,
                service=MonthService(days, days),
                headcount=10,
                hired_on=hired_on,
                subsector=subsector,
                seasonal_term=seasonal,
            ),
        )
    (balance,) = [b for b in account.balances if b.bucket is bucket]
    return balance


@pytest.mark.parametrize(
    ("hired_on", "subsector", "hours"),
    [
        (date(2025, 12, 1), None, "0"),
        (date(2023, 12, 1), None, "36"),
        (date(2021, 12, 1), None, "72"),
        (date(2025, 12, 1), _BALNEARI, "0"),
        (date(2023, 12, 1), _BALNEARI, "38"),
        (date(2021, 12, 1), _BALNEARI, "76"),
        (date(2017, 1, 1), _BALNEARI, "76"),
    ],
)
def test_the_ramp_of_the_generalita_and_of_the_balneari(
    hired_on: date, subsector: str | None, hours: str
) -> None:
    """ROL 0, then half, then whole; 76 for the balneari."""
    balance = _year_balance(LeaveBucket.ROL, hired_on=hired_on, subsector=subsector)
    assert balance.accrued == Decimal(hours)
    assert balance.exact


def test_the_ex_festivita_are_due_from_the_hire() -> None:
    """The 32 hours of c. 4 for the first two years too: 32 + 38 = 70."""
    hired = date(2023, 12, 1)
    rol = _year_balance(LeaveBucket.ROL, hired_on=hired, subsector=_BALNEARI)
    ex = _year_balance(LeaveBucket.EX_FESTIVITA, hired_on=hired, subsector=_BALNEARI)
    assert ex.accrued + rol.accrued == Decimal(70)


@pytest.mark.parametrize(("subsector", "hours"), [(None, "72"), (_BALNEARI, "76")])
def test_a_seasonal_or_peak_fixed_term_is_spared_the_ramp(
    subsector: str | None, hours: str
) -> None:
    """C. 5: the whole reduction from the hire."""
    balance = _year_balance(
        LeaveBucket.ROL, hired_on=date(2025, 12, 1), subsector=subsector, seasonal=True
    )
    assert balance.accrued == Decimal(hours)
    assert balance.exact


def test_an_unknown_cause_takes_the_ramp_inexact() -> None:
    """Not stated seasonal or peak: the ramp, marked inexact where it reduces."""
    reduced = _year_balance(LeaveBucket.ROL, hired_on=date(2025, 12, 1), seasonal=None)
    assert reduced.accrued == 0
    assert not reduced.exact
    whole = _year_balance(LeaveBucket.ROL, hired_on=date(2021, 12, 1), seasonal=None)
    assert whole.accrued == Decimal(72)
    assert whole.exact


def test_an_unknown_hire_takes_the_first_step_inexact() -> None:
    """Without the hire date the ramp starts at its first step."""
    balance = _year_balance(LeaveBucket.ROL, hired_on=None, seasonal=None)
    assert balance.accrued == 0
    assert not balance.exact


@pytest.mark.parametrize(
    ("contract", "expected"),
    [
        (FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL), True),
        (FixedTerm(naspi_exclusion=NaspiExclusion.NONE, peak_period=True), True),
        (FixedTerm(peak_period=True), True),
        (FixedTerm(naspi_exclusion=NaspiExclusion.NONE, peak_period=False), False),
        (FixedTerm(naspi_exclusion=NaspiExclusion.NONE), None),
        (FixedTerm(peak_period=False), None),
    ],
)
def test_the_seasonal_or_peak_fact_of_the_contract(
    contract: FixedTerm, expected: bool | None
) -> None:
    """Art. 89 through the DPR 1525/1963 exclusion, art. 90 stated."""
    assert contract.seasonal_or_peak is expected


def test_the_peak_period_is_a_bool() -> None:
    """A non-bool fact is refused."""
    with pytest.raises(InvalidInputError, match="peak_period"):
        FixedTerm(peak_period="yes")  # type: ignore[arg-type]
