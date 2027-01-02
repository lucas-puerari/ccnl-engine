"""Portieri Confedilizia: the month of each profile, the lodging, December.

Agreement of 30 October 2025, Tables A to D (PDF pp. 2-12) and arts. 36, 111,
116, 119, 125 to 130.  Art. 36 c. 6 (p. 36): the apprentices at 80%, 85% and 90%
over thirds of 36 months (B1, C3) or 24 (B2, B4, C4, D1, D3).  Art. 116 (p. 72):
the third element, "ridotto di € 5,16", stays "ad personam".  Art. 129 (p. 78):
the first day the service counts for the increments; those "maturati fino al 31
dicembre 2003" keep their old amount.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    IndividualElement,
    LodgingHeating,
    PensionFundEnrolment,
    ServiceLodging,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.portieri_cases import item, month

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")


@pytest.mark.parametrize(
    ("level", "base", "scatti"),
    [
        ("C3", "1795.94", "33.34"),
        ("C4", "1512.61", "26.66"),
        ("D1", "1439.90", "20.00"),
        ("D3", "1438.58", "20.00"),
    ],
)
def test_the_tables_of_2026(level: str, base: str, scatti: str) -> None:
    """Tables C and D for 2026 and two increments of the profile."""
    result = month(level, 4)

    assert item(result, "base_salary") == Decimal(base)
    assert item(result, "seniority") == Decimal(scatti)


def test_the_first_job_of_an_office_clerk() -> None:
    """Table C, C4 "1° impiego": 1,290.52 in the first twelve months."""
    new = EmploymentPeriod(date(2026, 4, 1))

    result = month("C4_PRIMO_IMPIEGO", 4, employment_period=new)

    assert item(result, "base_salary") == Decimal("1290.52")


@pytest.mark.parametrize(
    ("level", "months", "pay"),
    [
        ("B1", 0, "1273.69"),
        ("B1", 12, "1353.29"),
        ("B1", 24, "1432.90"),
        ("C3", 0, "1436.75"),
        ("B2", 8, "1286.56"),
        ("B4", 0, "1125.54"),
        ("C4", 0, "1210.09"),
        ("C4", 8, "1285.72"),
        ("C4", 16, "1361.35"),
        ("D1", 7, "1151.92"),
        ("D3", 16, "1294.72"),
    ],
)
def test_the_thirds_of_the_apprenticeship(level: str, months: int, pay: str) -> None:
    """80%, 85% and 90% of the month of the profile, from month 12 or 8 on.

    The profiles B are paid the 181.33 hours of April, at the hour of that
    percentage: 1,291.24 / 173 = 7.463 for a B1 in the second year.
    """
    result = month(
        level,
        4,
        contract_type=Apprentice(months),
        employment_period=EmploymentPeriod(date(2026, 4, 1)),
    )

    assert item(result, "base_salary") == Decimal(pay)


@pytest.mark.parametrize(
    ("level", "hired", "paid"),
    [
        ("C4", date(1998, 1, 1), "116.97"),
        ("C3", date(1985, 1, 1), "159.18"),
        ("B1", date(1985, 1, 1), "134.94"),
        ("B2", date(1984, 1, 1), "166.08"),
        ("B5", date(1998, 1, 1), "91.69"),
        ("A3", date(2000, 1, 1), "77.75"),
        ("A3", date(1980, 1, 1), "104.25"),
        ("A3", date(1979, 12, 1), "102.00"),
        ("A4", date(1975, 1, 1), "102.00"),
        ("A3", date(1970, 12, 1), "95.28"),
        ("A6", date(1999, 1, 1), "70.00"),
        ("D3", date(2005, 1, 1), "60.00"),
        ("D4", date(2010, 1, 1), "40.00"),
        ("D1", date(2023, 4, 2), None),
        ("D1", date(2023, 4, 1), "10.00"),
    ],
)
def test_the_old_and_the_new_increments(
    level: str, hired: date, paid: str | None
) -> None:
    """Each increment at the amount of its day, on the service of art. 129.

    In April 2026, or on the thirteenth, a whole month, for B and D4:

    - C4 of 1998: nine, one of January 2001 at 10.33 and eight at 13.33;
    - C3 of 1985, counted from 1995: ten, 1998 and 2001 at 12.91, one of
      January 2004 and seven later at 16.67, 25.82 + 133.36 = 159.18;
    - B1 of 1985, counted from 2000: eight, 13.84 and seven at 17.30;
    - B2 of 1984: twelve, six up to 2002 at 12.11 and six at 15.57;
    - B5 of 1998: nine, one at 8.65 and eight at 10.38;
    - A3 of 2000: eight, one at 7.75 and seven at 10.00;
    - A3 of January 1980: the eighth matures on 1 January 2004, seven at 7.75 and
      five at 10.00, 104.25; of December 1979: the eighth on 1 December 2003, 62.00
      and four at 10.00, as for who came in 1975;
    - A3 of December 1970: one of December 1973 at 1.03, seven at 7.75, four at
      10.00;
    - A6 of 1999, counted from December 2003: seven at 10.00;
    - D3 of 2005 from April 2008: six; D4 of 2010 from January 2013: four;
    - D1: 36 months are complete on 1 April 2026 for who was hired on the 1st.
    """
    run = PayrollRun.thirteenth(2026, 12) if level[0] == "B" or level == "D4" else None
    result = month(
        level, 12 if run else 4, run=run, employment_period=EmploymentPeriod(hired)
    )

    assert item(result, "seniority") == (None if paid is None else Decimal(paid))


def test_a_cleaner_of_a_few_hours() -> None:
    """A B5 of 6 hours in April: 21 x 1.2 hours and two of holiday, 27.2.

    15% of 1,264.51 and of 20.76 of increments, 192.79 / 173 x 27.2 = 30.31.
    """
    result = month(
        "B5",
        4,
        weekly_hours=WeeklyHours(Decimal(6)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert item(result, "allowance_B5_ORARIO_RIDOTTO") == Decimal("30.31")


def test_the_third_element_of_the_old_agreements() -> None:
    """Originally 25.16: 20.00 a month, in the pay and in the TFR.

    1,399.32 / 13.5 = 103.65, less 0.50% of the 1,511.38 INPS counts at least, 7.56.
    """
    element = IndividualElement("terzo_elemento", Decimal("20.00"), absorbable=False)

    result = month("A3", 4, individual_elements=(element,))

    assert item(result, "allowance_terzo_elemento") == Decimal("20.00")
    assert item(result, "tfr_") == Decimal("96.09")


def _lodging(heating: LodgingHeating, **more: object) -> ServiceLodging:
    return ServiceLodging(
        heating=heating,
        cadastral_income=Decimal(600),
        employer_expenses=Decimal(0),
        **more,  # type: ignore[arg-type]
    )


_SUBSTITUTE = _lodging(LodgingHeating.SUBSTITUTE, heating_months=frozenset({4}))
_REFUND = _lodging(LodgingHeating.AUTONOMOUS, autonomous_heating_refund=Decimal(80))


@pytest.mark.parametrize("away", [False, True], ids=["at-work", "unpaid-month"])
@pytest.mark.parametrize(
    ("lodging", "code", "paid"),
    [
        (_SUBSTITUTE, "RISCALDAMENTO_SOSTITUTIVA", "33.96"),
        (_REFUND, "RIMBORSO_RISCALDAMENTO_AUTONOMO", "80.00"),
    ],
    ids=["substitute", "refund"],
)
def test_the_heating_of_the_lodging(
    lodging: ServiceLodging, code: str, paid: str, *, away: bool
) -> None:
    """Paid in a month wholly without pay too: the porter lives there still."""
    leave = AbsenceEvent(
        date(2026, 4, 1), Decimal(208), end_date=date(2026, 4, 30), working_days=26
    )

    result = month("A2", 4, *((leave,) if away else ()), service_lodging=lodging)

    assert item(result, f"allowance_{code}") == Decimal(paid)
    assert (item(result, "2026-04-regular_evt0") == Decimal("1260.42")) is away


def test_a_lodging_with_central_heating() -> None:
    """No cash; 30% of the cadastral income of 600.00 over 12 is a fringe, 15.00."""
    result = month("A2", 4, service_lodging=_lodging(LodgingHeating.CENTRAL))

    assert item(result, "allowance") is None
    assert item(result, "2026-04-regular_evt0") == Decimal("15.00")


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        (date(2020, 1, 1), "1379.32"),
        (date(2026, 3, 17), "1132.77"),
        (date(2026, 3, 18), "1019.49"),
    ],
)
def test_the_christmas_bonus(hired: date, paid: str) -> None:
    """Art. 130 c. 3: fifteen days count as a month.

    From 17 March ten twelfths of 1,359.32, from the 18th nine.
    """
    result = month(
        "A3",
        12,
        run=PayrollRun.thirteenth(2026, 12),
        employment_period=EmploymentPeriod(hired),
    )

    bonus = (item(result, "base_salary") or 0) + (item(result, "seniority") or 0)
    assert bonus == Decimal(paid)


@pytest.mark.parametrize(
    ("number", "worker", "employer"), [(3, "12.09", "43.44"), (4, "8.47", "31.56")]
)
def test_the_pension_fund(number: int, worker: str, employer: str) -> None:
    """A C4 of 1,539.27 joins Fon.Te. on 12 March: 0.55% and 2.05%.

    8.47 and 31.56 a month; March adds the enrolment, 3.62 and 11.88.
    """
    joined = PensionFundEnrolment(
        "FONTE", Decimal("0.0055"), tfr_to_fund=True, enrolled_on=date(2026, 3, 12)
    )

    rest_day = ("03-19",) if number == 3 else ()
    result = month("C4", number, as_permit=rest_day, pension_fund=joined)

    assert item(result, "pension_fund_employee") == Decimal(worker)
    assert item(result, "pension_fund_employer") == Decimal(employer)


@pytest.mark.parametrize(
    ("level", "base"),
    [
        ("A1", "1240.42"),
        ("A2", "1240.42"),
        ("A5", "1240.42"),
        ("A3", "1359.32"),
        ("A4", "1359.32"),
        ("A6", "1299.79"),
        ("A7", "1299.79"),
        ("A8", "1361.48"),
        ("A9", "1361.48"),
    ],
)
def test_the_porters_tables_of_2026(level: str, base: str) -> None:
    """Tables A, A-bis, A-ter and A-quater (pp. 2, 4, 6, 8), the salario of 2026."""
    assert item(month(level, 4), "base_salary") == Decimal(base)


@pytest.mark.parametrize(
    ("level", "base", "scatti", "function"),
    [("C1", "2236.10", "46.66", "155.00"), ("C2", "2050.57", "40.00", None)],
)
def test_the_managers(level: str, base: str, scatti: str, function: str | None) -> None:
    """Table C (p. 11), two increments of 23.33 or 20.00 (art. 127, p. 77).

    Art. 30 (p. 32): 155.00 of function allowance to a C1 alone.
    """
    result = month(level, 4)

    assert item(result, "base_salary") == Decimal(base)
    assert item(result, "seniority") == Decimal(scatti)
    assert item(result, "allowance_QUADRO_FUNZIONE") == (
        None if function is None else Decimal(function)
    )


@pytest.mark.parametrize(
    ("lodging", "paid"),
    [
        (_lodging(LodgingHeating.CENTRAL, non_resident_rooms=4), "46.00"),
        (
            _lodging(LodgingHeating.CENTRAL, lodging_from=date(2026, 5, 1)),
            "123.31",
        ),
    ],
    ids=["substitute-by-room", "probation"],
)
def test_the_substitute_of_the_housing(lodging: ServiceLodging, paid: str) -> None:
    """Table A (p. 3): 4 rooms x 11.50 (art. 27) and 123.31 in probation (art. 33)."""
    result = month("A2", 4, service_lodging=lodging)

    assert item(result, "allowance") == Decimal(paid)


@pytest.mark.parametrize(("level", "tfr"), [("A1", "85.80"), ("A2", "87.49")])
def test_the_lodging_in_kind_enters_the_tfr(level: str, tfr: str) -> None:
    """Art. 134 c. 3 (p. 80): 19.34, 1.72 and 1.72 for a porter with lodging.

    1,260.42 / 13.5 = 93.36 and 1,283.20 / 13.5 = 95.05, less 7.56, 0.50% of the
    1,511.38 INPS counts at least.
    """
    assert item(month(level, 4), "tfr_") == Decimal(tfr)
