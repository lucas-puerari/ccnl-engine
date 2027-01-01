"""The days an insured absence deducts, and the daily base on the run's pay.

INAIL's daily injury base includes x 13 / 12 for the 13th month of Chimica.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.base.rules import run_daily_base
from italian_payroll_engine.absence.insured.days.rules import deducted_days
from italian_payroll_engine.absence.insured.injury.integration.rules import tops_up
from italian_payroll_engine.absence.insured.injury.services import injury_pay
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.models import (
    InjuryIntegrationBand,
    InjuryRules,
)
from italian_payroll_engine.absence.insured.rules import InsuredPay, MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.sickness.term.rules import DailyQuota
from tests.unit.italian_payroll_engine.builders import _series

_EDR = Allowance(
    code="EDR",
    description="EDR",
    monthly=TimeSeries.model_validate(_series("26.00")),
    provenance=None,
)
_PAY = MonthPay(
    chain=MonthlyPayChain(
        base=Decimal(2600), seniority=Decimal(52), allowances=((_EDR, Decimal(26)),)
    ),
    quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
    extra_months=2,
    employee_rate=Decimal("0.0919"),
)


def test_each_day_takes_a_26th_of_base_seniority_and_allowances() -> None:
    """Monday and Tuesday 2 and 3 March: 2 x (100 + 2 + 1) = 206."""
    assert deducted_days(_PAY, (date(2026, 3, 2), date(2026, 3, 3))) == (
        Decimal(2),
        Decimal(206),
    )


def test_no_day_deducts_a_decimal_zero() -> None:
    """No day: zero units, a Decimal and not the int of an empty sum."""
    units, pay = deducted_days(_PAY, ())

    assert (units, pay) == (Decimal(0), Decimal(0))
    assert isinstance(units, Decimal)


def test_the_daily_base_carries_the_extra_months() -> None:
    """2,678 / 26 plus the rateo of two extra months, 2,678 x 2 / (12 x 26)."""
    monthly = Decimal(2678)

    assert run_daily_base(_PAY, 26) == (monthly / 26 + monthly * 2 / (Decimal(12) * 26))


def test_a_partial_month_takes_the_quota_of_every_component() -> None:
    """2 and 3 March at a 26th: (100 + 2 + 1) x 2 = 206."""
    assert _PAY.deducted(date(2026, 3, 2), date(2026, 3, 3)) == (
        Decimal(2),
        Decimal(206),
    )


def test_an_hourly_quota_counts_the_hours_of_each_day() -> None:
    """Two days of 8 hours of 168: 2,600, 52 and 26 x 16 / 168, each rounded."""
    hourly = MonthPay(
        chain=_PAY.chain,
        quota=DailyQuota(DailyDivisorMethod.BY_HOURLY, Decimal(168), Decimal(8)),
        extra_months=2,
        employee_rate=Decimal("0.0919"),
    )

    assert hourly.deducted(date(2026, 3, 2), date(2026, 3, 3)) == (
        Decimal(16),
        Decimal("247.62") + Decimal("4.95") + Decimal("2.48"),
    )


_THREE_THOUSAND = MonthPay(
    chain=MonthlyPayChain(base=Decimal(3000), seniority=Decimal(0), allowances=()),
    quota=DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
    extra_months=1,
    employee_rate=Decimal("0.0919"),
)


def _statutory(
    first: date, last: date, injury_on: date, rules: InjuryRules | None = None
) -> InsuredPay:
    """Return statutory injury pay with optional integration rules.

    Returns:
        The insured pay for the given dates.
    """
    return injury_pay(
        first,
        last,
        injury_on,
        _THREE_THOUSAND,
        Decimal(173),
        Decimal(40),
        load_insured_absence_rates().injury,
        rules,
    )


def test_an_injury_without_a_clause_is_paid_by_the_law() -> None:
    """Injured 2 March to 13 March, pay in 30ths of 3,000.

    The employer pays 60% of 3-5 March, 180.00; INAIL 60% of 3000 / 173 x 40 /
    6 = 115.61, with a twelfth for the 13th 125.24, for the 8 days from the
    6th, 601.16.
    """
    day = date(2026, 3, 2)

    assert _statutory(day, date(2026, 3, 13), day) == InsuredPay(
        units=Decimal(11),
        deduction=Decimal("1100.00"),
        indemnity=Decimal("601.16"),
        days=8,
        integration=Decimal(0),
        carenza=Decimal("180.00"),
        carenza_units=Decimal(3),
    )


def test_the_ninetieth_day_is_the_last_at_60_percent() -> None:
    """Injured on 1 December: 1 March is day 90, then 30 days at 75%.

    (0.60 + 30 x 0.75) x 125.240848 = 2893.06; no waiting day in March.
    """
    paid = _statutory(date(2026, 3, 1), date(2026, 3, 31), date(2025, 12, 1))

    assert (paid.indemnity, paid.days) == (Decimal("2893.06"), 31)
    assert (paid.carenza, paid.carenza_units) == (Decimal(0), Decimal(0))
    assert (paid.units, paid.deduction) == (Decimal(30), Decimal("3000.00"))


def test_an_injury_with_a_ccnl_carenza_and_top_up() -> None:
    """Injured Monday 2 March, unable to 13 March, 3,000 a month in 30ths.

    The 11 days after the injury day are deducted, 1,100.00; the carenza of
    3 days, 300.00, at the CCNL 100% (the statutory 60% gives 180.00); INAIL
    pays 60% of 3,000 / 173 x 40 / 6 on 8 days, 601.16; the CCNL tops the
    INAIL share up to the whole pay of those days: 1,100 - 300 - 601.16 =
    198.84.
    """
    work = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert work is not None
    assert work.insured_absence is not None
    clause = work.insured_absence.injury
    assert clause is not None
    rules = clause.model_copy(
        update={
            "carenza_rate": Decimal(1),
            "integration_rate": Decimal(1),
            "net_basis": False,
        }
    )
    paid = injury_pay(
        date(2026, 3, 2),
        date(2026, 3, 13),
        date(2026, 3, 2),
        _THREE_THOUSAND,
        Decimal(173),
        Decimal(40),
        load_insured_absence_rates().injury,
        rules,
    )

    assert (paid.deduction, paid.carenza, paid.indemnity, paid.integration) == (
        Decimal("1100.00"),
        Decimal("300.00"),
        Decimal("601.16"),
        Decimal("198.84"),
    )


def _banded(*bands: tuple[int, str]) -> InjuryRules:
    work = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert work is not None
    assert work.insured_absence is not None
    clause = work.insured_absence.injury
    assert clause is not None
    return clause.model_copy(
        update={
            "carenza_rate": Decimal(1),
            "integration_rate": None,
            "seniority_bands": (),
            "integration_bands": tuple(
                InjuryIntegrationBand(day_from=d, rate=Decimal(r)) for d, r in bands
            ),
            "net_basis": False,
        }
    )


def _injured(last: date, rules: InjuryRules) -> tuple[Decimal, Decimal]:
    paid = injury_pay(
        date(2026, 3, 2),
        last,
        date(2026, 3, 2),
        _THREE_THOUSAND,
        Decimal(173),
        Decimal(40),
        load_insured_absence_rates().injury,
        rules,
    )
    return paid.indemnity, paid.integration


def test_the_top_up_follows_the_bands_of_the_days() -> None:
    """DMO art. 172: 90% from day 4 to day 19, 100% from day 20.

    Injured 2 March, unable to 31 March, pay in 30ths: days 4-19 (6-21
    March, 16 days) reach 90% of 1,600.00 and days 20-29 (22-31 March,
    nine payable days: the 31st is not a 30th) 900.00; the top-up is the
    2,340.00 less the INAIL share of the same days.
    """
    indemnity, integration = _injured(
        date(2026, 3, 31), _banded((4, "0.90"), (20, "1"))
    )

    assert integration == Decimal("2340.00") - indemnity


def test_a_band_at_zero_ends_the_top_up() -> None:
    """100% from day 4 to day 9 only: 600.00 less the INAIL share of those 6.

    INAIL pays days 4 to 11 (6-13 March), 601.16 for 8 days; the top-up
    runs on days 4 to 9, so only 6 of them are set against it: 600.00 less
    6 x the unrounded daily INAIL pay = 450.87, or 149.13. Days 10 and 11
    keep their indemnity and take nothing from the days before.
    """
    indemnity, integration = _injured(date(2026, 3, 13), _banded((4, "1"), (10, "0")))

    assert (indemnity, integration) == (Decimal("601.16"), Decimal("149.13"))


def test_the_days_before_the_first_band_still_count() -> None:
    """A day before the first band is not a day the top-up has ended."""
    rules = _banded((10, "1"), (20, "0"))

    assert tops_up(rules, date(2026, 3, 2), date(2026, 3, 8)) is True
    assert tops_up(rules, date(2026, 3, 2), date(2026, 3, 12)) is True
    assert tops_up(rules, date(2026, 3, 2), date(2026, 3, 22)) is False


def test_a_rate_and_bands_are_rejected_together() -> None:
    """One top-up shape a clause."""
    rules = _banded((4, "1"))
    with pytest.raises(ValidationError, match="not both"):
        InjuryRules.model_validate(
            rules.model_dump() | {"integration_rate": Decimal(1)}
        )


def test_bands_out_of_day_order_are_rejected() -> None:
    """The bands follow the days of the inability."""
    rules = _banded((4, "1"))
    dumped = rules.model_dump()
    dumped["integration_bands"] = [
        {"day_from": 20, "rate": Decimal(1)},
        {"day_from": 4, "rate": Decimal("0.9")},
    ]
    with pytest.raises(ValidationError, match=r"must be in order; got \[\(0, 20\)"):
        InjuryRules.model_validate(dumped)
    dumped["integration_bands"] = [
        {"month_from": 5, "rate": Decimal(1)},
        {"day_from": 4, "rate": Decimal("0.9")},
    ]
    with pytest.raises(ValidationError, match=r"must be in order; got \[\(5, 0\)"):
        InjuryRules.model_validate(dumped)


@pytest.mark.parametrize(
    ("injury_on", "months", "starts_on"),
    [
        (date(2026, 1, 9), 5, date(2026, 6, 10)),
        (date(2025, 8, 31), 6, date(2026, 3, 1)),
        (date(2026, 1, 30), 1, date(2026, 3, 1)),
    ],
    ids=["mid-month", "month-end", "shorter-month"],
)
def test_a_band_by_the_month_follows_the_calendar(
    injury_on: date, months: int, starts_on: date
) -> None:
    """Whole months from the day after the injury; a day band from the injury."""
    band = InjuryIntegrationBand(month_from=months, rate=Decimal("0.5"))

    assert band.starts_on(injury_on) == starts_on
    assert InjuryIntegrationBand(day_from=4, rate=Decimal(1)).starts_on(
        date(2026, 1, 9)
    ) == date(2026, 1, 13)


def test_a_month_band_at_zero_ends_the_top_up() -> None:
    """100% from day 4 for a month from 3 March: to 2 April, then nothing."""
    ended = InjuryIntegrationBand(month_from=1, rate=Decimal(0))
    rules = _banded((4, "1"))
    rules = rules.model_copy(
        update={"integration_bands": (*rules.integration_bands, ended)}
    )

    assert tops_up(rules, date(2026, 3, 2), date(2026, 4, 2)) is True
    assert tops_up(rules, date(2026, 3, 2), date(2026, 4, 3)) is False


@pytest.mark.parametrize("start", [{}, {"day_from": 4, "month_from": 5}])
def test_a_band_starts_from_a_day_or_a_month(start: dict[str, int]) -> None:
    """One of the two, not both and not neither."""
    with pytest.raises(ValidationError, match="from a day or from a month"):
        InjuryIntegrationBand.model_validate({**start, "rate": Decimal(1)})
