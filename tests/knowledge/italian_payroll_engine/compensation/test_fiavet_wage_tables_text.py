"""Fiavet Art. 147 (2024 renewal PDF pp. 25-26), Arts. 148, 152 (2019).

Art. 148 p. 57: "I valori di paga base per le agenzie minori sono ridotti".
Art. 148 p. 58 says the reduced base already includes contingency. Level 4
in March 2026: 1640.69 - 13.43 = 1627.26, not 1627.01.
Art. 152 p. 59: "compenso orario omnicomprensivo lordo rapportato ad un
servizio minimo di quattro ore". Fallback level 5: (4 + 5) x 13.15 = 118.35.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_AGREEMENT = "agenzie-viaggio-fiavet"
_LEVELS = ("QA", "QB", "1", "2", "3", "4", "5", "6S", "6", "7")
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


@pytest.mark.parametrize(
    ("tranche", "increments"),
    [
        (date(2024, 7, 1), "71.26 65.98 61.47 56.18 52.99 50 46.89 45.09 44.45 41.65"),
        (date(2025, 9, 1), "57.01 52.78 49.18 44.95 42.39 40 37.51 36.07 35.56 33.32"),
        (date(2026, 9, 1), "57.01 52.78 49.18 44.95 42.39 40 37.51 36.07 35.56 33.32"),
        (date(2027, 6, 1), "42.76 39.59 36.88 33.71 31.79 30 28.13 27.05 26.67 24.99"),
        (date(2027, 12, 1), "57.01 52.78 49.18 44.95 42.39 40 37.51 36.07 35.56 33.32"),
    ],
    ids=["july-2024", "september-2025", "september-2026", "june-2027", "december-2027"],
)
def test_renewal_table_adds_each_printed_tranche(
    tranche: date, increments: str
) -> None:
    """The minimum rises by each printed amount at the actual tranche boundary."""
    previous = date.fromordinal(tranche.toordinal() - 1)
    levels = {level.code: level for level in load_ccnl(_AGREEMENT).levels}
    for code, increase in zip(_LEVELS, increments.split(), strict=True):
        base = levels[code].base_salary.value_at(previous)
        assert base is not None
        assert levels[code].base_salary.value_at(tranche) == base + Decimal(increase)


def test_june_2024_starting_minima() -> None:
    """The baseline is the national table as of 30 June 2024, not 2019 rates."""
    printed = (
        "2210.16 2046.20 1906.44 1742.47 1643.37 "
        "1550.69 1454.28 1398.37 1378.55 1291.81"
    )
    assert {
        level.code: level.base_salary.value_at(date(2024, 6, 30))
        for level in load_ccnl(_AGREEMENT).levels
    } == dict(zip(_LEVELS, map(Decimal, printed.split()), strict=True))


@pytest.mark.parametrize(
    ("level", "original", "reduction"),
    [
        ("1", "2017.09", "17.04"),
        ("2", "1843.60", "16.01"),
        ("3", "1738.75", "14.46"),
        ("4", "1640.69", "13.43"),
        ("5", "1538.68", "12.39"),
        ("6S", "1479.53", "11.88"),
        ("6", "1458.56", "11.36"),
        ("7", "1366.78", "10.85"),
    ],
    ids=[
        "level-1",
        "level-2",
        "level-3",
        "level-4",
        "level-5",
        "level-6s",
        "level-6",
        "level-7",
    ],
)
def test_minor_agency_reduces_the_bundled_minimum_once(
    level: str, original: str, reduction: str
) -> None:
    """The art. 148 c. 3 contingency is included, not a second subtraction."""
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        employment={"level_code": level},
        employer={"subsector": "agenzie_minori"},
    )
    assert amount(result, "base_salary_2026-03-regular") == (
        Decimal(original) - Decimal(reduction)
    )


def test_probation_pays_the_contractual_level_minimum() -> None:
    """Signed 2019 p. 44 Art. 105(3): level 4 in March receives EUR 1640.69."""
    hired = date(2026, 3, 1)
    probation = EmploymentPeriod(hired, probation_until=date(2026, 3, 31))
    result = run("regular", 3, ccnl=_AGREEMENT, hired=hired, period=probation)
    assert amount(result, "base_salary_2026-03-regular") == Decimal("1640.69")


def _extra(level: str, local: str = "0") -> PeriodResult:
    return run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        employment={
            "level_code": level,
            "roles": frozenset({"extra"}),
            "contract_type": FixedTerm(renewals=0),
        },
        facts={
            "ordinary_hours_worked": ContributableHours(
                Decimal(7), services=(Decimal(2), Decimal(5))
            ),
            "hourly_pay_elements": Decimal(local),
        },
    )


@pytest.mark.parametrize(
    ("level", "rate"),
    [("4", "13.80"), ("5", "13.15"), ("6S", "12.58"), ("6", "12.42"), ("7", "11.63")],
    ids=["level-4", "level-5", "level-6s", "level-6", "level-7"],
)
def test_extra_service_pays_each_four_hour_floor_inclusively(
    level: str, rate: str
) -> None:
    """Each of the two services is paid for at least four hours; no double accrual."""
    result = _extra(level)
    assert result.period_gross == 9 * Decimal(rate)
    assert result.extra_months == ()
    assert result.leave_balances == ()
    assert not any(
        e.amount for e in result.ledger_entries if e.account is AccountKind.TFR_ACCRUAL
    )


def test_extra_local_amount_is_added_to_national_floor() -> None:
    """A higher local rate of EUR 14 adds EUR 0.85 an hour: 9 x 14 = 126."""
    assert _extra("5", "0.85").period_gross == Decimal(126)
