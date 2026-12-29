"""Fopen and Pegaso on the CCNL Elettrici, arts. 15, 39 and 46 (11 February 2025).

The rates of the founding agreements on the pay useful for the TFR, Fopen
1.35% and Pegaso 1.21% on each side (note informative 2026), "in aggiunta"
to which the company pays 20 EUR on 14 monthly payments (art. 46 c. 1), 3 EUR
more in 2026 and 4 in 2027 (protocol, p. 98).

For the workers hired from 1 January 2020 the "misure periodiche", one a year
up to ten (table of p. 111), replace the two-yearly increments unless they opt
for these (art. 39 c. 5-6).  Level BS: increment 31.97, yearly amount 19.18.

January 2026, minimum and EDR of level BS 2552.73:

- hired on 1 January 2022: 4 x 19.18 + 23.00 = 99.72; 1.35% = 34.4619 ->
  34.46; employer 134.18, solidarity 13.42;
- the same worker with the option: 2 x 31.97 = 63.94 in the pay, 2616.67;
  1.35% = 35.325 -> 35.33 (35.32505); employer 58.33, solidarity 5.83;
- the TFR alone: 4 x 19.18 = 76.72, solidarity 7.67, no rate and no 23;
- hired on 1 January 2017, asked on 1 June 2024 (c. 7): 3 increments stay,
  95.91, pay 2648.64; the years count from 1 January 2023: 3 x 19.18 + 23.00
  = 80.54; 1.35% = 35.75664 -> 35.76; employer 116.30, solidarity 11.63.
  Three increments took six of the ten years: four amounts at most.
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    InvalidInputError,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    PensionFundEnrolment,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.pension_fund.builders import posted, shares
from tests.knowledge.italian_payroll_engine.support import (
    EMPLOYER,
    ENGINE,
    regular_period,
)

pytestmark = pytest.mark.census("elettrico-elettricita-futura")

_SLUG = "elettrico-elettricita-futura"
_HIRED_2022 = date(2022, 1, 1)
_HIRED_2017 = date(2017, 1, 1)
_ASKED = date(2024, 6, 1)
_PAY = Decimal("2552.73")


def _worker(
    hired: date,
    *,
    fund: tuple[str, str] = ("FOPEN", "0.0135"),
    level: str = "BS",
    to_fund: bool | None = None,
    asked_on: date | None = None,
    hours: WeeklyHours | None = None,
) -> Employment:
    code, rate = fund
    return Employment(
        ccnl_id=_SLUG,
        level_code=level,
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(hired),
        contract_type=Permanent(),
        weekly_hours=hours,
        full_time_weekly_hours=None if hours is None else WeeklyHours(Decimal(38)),
        pension_fund=PensionFundEnrolment(
            code,
            Decimal(rate),
            tfr_to_fund=True,
            enrolled_on=hired,
            seniority_to_fund=to_fund,
            seniority_converted_on=asked_on,
        ),
    )


def _run(worker: Employment, year: int = 2026) -> PeriodResult:
    return regular_period(year=year, month=1, employment=worker)


def _fixed(result: PeriodResult) -> object:
    decision = next(
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    )
    return decision.inputs["contractual"]


def test_hired_in_2022_four_years_to_the_fund() -> None:
    """Art. 46 c. 3: four amounts to the fund and no increment in the pay."""
    result = _run(_worker(_HIRED_2022))
    assert result.period_gross == _PAY
    assert posted(result) == shares("134.18", "34.46", "13.42")


def test_the_option_for_the_increments_keeps_them_in_the_pay() -> None:
    """Art. 39 c. 6: two increments in the pay, the 23 EUR alone to the fund."""
    result = _run(_worker(_HIRED_2022, to_fund=False))
    assert result.period_gross == _PAY + 2 * Decimal("31.97")
    assert posted(result) == shares("58.33", "35.33", "5.83")


def test_the_tfr_alone_keeps_the_yearly_amounts() -> None:
    """Art. 46 c. 3 asks for the membership, not for the worker's share."""
    result = _run(_worker(_HIRED_2022, fund=("FOPEN", "0")))
    assert posted(result) == shares("76.72", "0", "7.67")


@pytest.mark.parametrize(
    ("hired", "increments"),
    [(date(2019, 12, 31), 3), (date(2020, 1, 1), 0)],
    ids=["2019", "2020"],
)
def test_the_rule_starts_with_the_hirings_of_2020(hired: date, increments: int) -> None:
    """Art. 39 c. 5: "i lavoratori assunti a partire dal 1° gennaio 2020"."""
    result = _run(_worker(hired))
    assert result.period_gross == _PAY + increments * Decimal("31.97")


def test_hired_in_2017_keeps_three_increments() -> None:
    """Art. 39 c. 7: three increments in the pay, three years to the fund."""
    result = _run(_worker(_HIRED_2017, to_fund=True, asked_on=_ASKED))
    assert result.period_gross == _PAY + 3 * Decimal("31.97")
    assert posted(result) == shares("116.30", "35.76", "11.63")


@pytest.mark.parametrize(
    ("year", "fixed"),
    [(2026, "99.72"), (2027, "100.72")],
    ids=["2026", "2027"],
)
def test_hired_before_2020_adds_four_years_at_most(year: int, fixed: str) -> None:
    """Hired in 2016, asked in June 2022: a fifth year of 2027 is not owed.

    4 x 19.18 + 23.00, then 4 x 19.18 + 24.00.
    """
    worker = _worker(date(2016, 1, 1), to_fund=True, asked_on=date(2022, 6, 1))
    assert _fixed(_run(worker, year)) == Decimal(fixed)


def test_an_apprentice_member_has_the_whole_amounts() -> None:
    """Level CS, hired in January 2025: 12.18 + 23.00, whatever the percentage."""
    worker = replace(
        _worker(date(2025, 1, 1), level="CS"), contract_type=Apprentice(12)
    )
    assert _fixed(_run(worker)) == Decimal("35.18")


def test_hired_in_2017_must_state_the_day_of_the_request() -> None:
    """The increments kept depend on it."""
    with pytest.raises(InvalidInputError, match="seniority_converted_on"):
        _run(_worker(_HIRED_2017, to_fund=True))


@pytest.mark.parametrize(
    ("year", "fixed"), [(2026, "23.00"), (2027, "24.00")], ids=["2026", "2027"]
)
def test_the_fixed_amount_by_year(year: int, fixed: str) -> None:
    """Protocol, p. 98: 20.00 and 3.00, then 20.00 and 4.00."""
    assert _fixed(_run(_worker(_HIRED_2017), year)) == Decimal(fixed)


@pytest.mark.parametrize("fund", [0, 1], ids=["fopen", "pegaso"])
def test_the_fixed_amount_of_2025(fund: int) -> None:
    """Art. 46 c. 1: 20.00 EUR before the protocol."""
    series = load_ccnl(_SLUG).parameters.employer_funds[fund].enrolled_monthly
    assert series is not None
    assert series.value_at(date(2025, 12, 31)) == Decimal("20.00")


def test_pegaso_rate() -> None:
    """1.21% = 30.888 -> 30.89 on each side, and the same 99.72."""
    result = _run(_worker(_HIRED_2022, fund=("PEGASO", "0.0121")))
    assert posted(result) == shares("130.61", "30.89", "13.06")


@pytest.mark.parametrize(
    ("level", "amount"),
    [
        ("QS", "29.41"),
        ("Q", "27.80"),
        ("ASS", "25.84"),
        ("AS", "23.89"),
        ("A1S", "22.72"),
        ("A1", "21.44"),
        ("BSS", "20.23"),
        ("BS", "19.18"),
        ("B1S", "18.10"),
        ("B1", "17.08"),
        ("B2S", "15.68"),
        ("B2", "14.29"),
        ("CS", "12.18"),
        ("C1", "10.60"),
    ],
    ids=lambda value: value,
)
def test_each_level_has_its_amount(level: str, amount: str) -> None:
    """Table of p. 111: one amount after the first year, with the 23.00."""
    result = _run(_worker(date(2025, 1, 1), level=level))
    assert _fixed(result) == Decimal(amount) + 23


def test_part_time_takes_its_share() -> None:
    """Art. 15 c. 4: 19 hours of 38, 99.72 / 2 = 49.86."""
    result = _run(_worker(_HIRED_2022, hours=WeeklyHours(Decimal(19))))
    assert _fixed(result) == Decimal("49.86")


@pytest.mark.parametrize(
    ("hired", "fixed"),
    [(_HIRED_2022, "99.72"), (date(2026, 7, 1), "11.50")],
    ids=["whole_year", "six_ratei"],
)
def test_the_thirteenth_owes_its_ratei(hired: date, fixed: str) -> None:
    """14 monthly payments: whole for a year, 23.00 x 6 / 12 for half."""
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.thirteenth(2026, 12),
            payment_date=date(2026, 12, 16),
            employment=_worker(hired),
            employer=EMPLOYER,
        )
    )
    assert _fixed(result) == Decimal(fixed)
