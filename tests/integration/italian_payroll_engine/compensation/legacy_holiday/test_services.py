"""Hand oracles for the two distinct Confapi former-worker clauses.

For level 5 in May 2026, EUR (2,195.87 + EDR 10.33) / 173 x 80/60 = EUR
17.00 (art. 38: the hourly pay counts the monthly compensi) for the single
Friday holiday (1 May), or EUR 12.00 after a EUR 5 company
holiday payment. December 2026 has two weekday holidays (8 and 25
December), so the same formula applies twice using the June 2026 pay.
January 2029 has Monday New Year and Saturday Epiphany: EUR (2,345.87 +
10.33) / 173 x (80/60) x 2 = EUR 36.32. The former Part One worker receives
11h10 only in December 2026: EUR 2,256.20 / 173 x 670/60 = EUR 145.63,
not twelve monthly instalments.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.compensation.legacy_holiday.services import (
    _holiday_count,
)
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult


def _result(
    year: int,
    month: int,
    roles: frozenset[str] | None,
    offset: Decimal | None = Decimal(0),
    hired: date = date(2025, 1, 1),
    ended: date | None = None,
    patron: str | None = None,
    termination: bool = False,
    elements: Decimal | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=(
                PayrollRun(RunKind.TERMINATION, month, year)
                if termination
                else PayrollRun.regular(year, month)
            ),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="metalmeccanico-confapi",
                level_code="5",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, ended),
                roles=roles,
                holiday_company_offset=offset,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), patron_saint_day=patron),
            facts=PeriodFacts(hourly_pay_elements=elements),
        )
    )


def _payment(result: PeriodResult, code: str) -> Decimal:
    return sum(
        (
            i.amount
            for i in result.pay_items
            if isinstance(i, FixedAllowanceEarning) and i.item_id.startswith(code)
        ),
        Decimal(0),
    )


def test_weekday_holiday_and_company_absorption() -> None:
    """May 2026: one Friday, EUR 17.00 gross; EUR 5 offset leaves 12.00."""
    roles = frozenset({"former_legal_operaio"})
    assert _payment(_result(2026, 5, roles), "former_operaio_holidays") == Decimal(
        "17.00"
    )
    assert _payment(
        _result(2026, 5, roles, Decimal(5)), "former_operaio_holidays"
    ) == Decimal("12.00")
    assert (
        _payment(_result(2026, 5, roles, Decimal(20)), "former_operaio_holidays") == 0
    )
    assert _payment(_result(2026, 3, roles), "former_operaio_holidays") == 0
    assert _payment(_result(2026, 5, frozenset()), "former_operaio_holidays") == 0
    assert _payment(_result(2026, 12, roles), "former_operaio_holidays") == Decimal(
        "34.78"
    )


def _count(
    year: int,
    month: int,
    period: EmploymentPeriod | None = None,
    patron: str | None = None,
) -> int:
    context = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                period_id=SimpleNamespace(year=year, month=month),
                employment_period=period,
                employer=SimpleNamespace(patron_saint_day=patron),
            ),
            repo=SimpleNamespace(load_national_holidays=load_national_holidays),
        ),
    )
    return _holiday_count(context)


@pytest.mark.census("metalmeccanico-confapi")
def test_annual_december_only() -> None:
    """December 2026: EUR 2,256.20 / 173 x 670/60 = EUR 145.63."""
    roles = frozenset({"former_part_one_2008"})
    old = date(2008, 12, 1)
    december = _result(2026, 12, roles, hired=old)
    assert _payment(december, "former_part_one_annual") == Decimal("145.63")
    assert _payment(_result(2026, 11, roles, hired=old), "former_part_one_annual") == 0
    assert _payment(_result(2026, 12, roles), "former_part_one_annual") == 0
    assert (
        _payment(
            _result(2026, 12, frozenset({"former_legal_operaio"}), hired=old),
            "former_part_one_annual",
        )
        == 0
    )
    assert any(i.fact == "roles" for i in _result(2026, 12, None, hired=old).issues)


def test_patron_holiday_within_service_and_not_double_counted() -> None:
    """June 2026 patron adds EUR 17.39 to the national EUR 17.39: EUR 34.78."""
    roles = frozenset({"former_legal_operaio"})
    assert _count(2026, 6, patron="06-24") == 2
    assert _count(2026, 6, patron="06-28") == 1
    assert _count(2026, 5, patron="05-01") == 1
    assert _count(2025, 2, patron="02-29") == 0
    assert _count(2026, 6, EmploymentPeriod(date(2026, 6, 25), None), "06-24") == 0
    assert _payment(
        _result(2026, 6, roles, patron="06-24"), "former_operaio_holidays"
    ) == Decimal("34.78")
    assert _payment(_result(2026, 6, roles), "former_operaio_holidays") == Decimal(
        "17.39"
    )


def test_standalone_termination_holiday_and_december_payment() -> None:
    """May 15 exit pays EUR 17.00; Dec 24 exit pays EUR 17.39 plus EUR 145.63."""
    worker = frozenset({"former_legal_operaio", "former_part_one_2008"})
    may = _result(
        2026,
        5,
        worker,
        hired=date(2008, 1, 1),
        ended=date(2026, 5, 15),
        termination=True,
    )
    assert _payment(may, "former_operaio_holidays") == Decimal("17.00")
    assert _payment(may, "former_part_one_annual") == 0
    december = _result(
        2026,
        12,
        worker,
        hired=date(2008, 1, 1),
        ended=date(2026, 12, 24),
        termination=True,
    )
    assert _payment(december, "former_operaio_holidays") == Decimal("17.39")
    assert _payment(december, "former_part_one_annual") == Decimal("145.63")
    before = _result(
        2026,
        11,
        worker,
        hired=date(2008, 1, 1),
        ended=date(2026, 11, 30),
        termination=True,
    )
    assert _payment(before, "former_part_one_annual") == 0


def test_unstated_offset_pays_in_full_with_a_notice() -> None:
    """May 2026, one Friday: EUR 17.00 paid, the offset a non-blocking notice."""
    roles = frozenset({"former_legal_operaio"})
    result = _result(2026, 5, roles, None)
    assert _payment(result, "former_operaio_holidays") == Decimal("17.00")
    assert not any(
        i.fact == "holiday_company_offset" for i in _result(2026, 3, roles, None).issues
    )
    (notice,) = (i for i in result.issues if i.fact == "holiday_company_offset")
    assert notice.code == "legacy_holiday_company_offset_unstated"
    assert notice.blocks is False


def test_stated_hourly_elements_raise_the_hour() -> None:
    """May 2026: ((2195.87 + 10.33) / 173 + 1.50) x 4 / 3 = 19.00 in place of 17.00."""
    result = _result(
        2026, 5, frozenset({"former_legal_operaio"}), elements=Decimal("1.50")
    )
    assert _payment(result, "former_operaio_holidays") == Decimal("19.00")
