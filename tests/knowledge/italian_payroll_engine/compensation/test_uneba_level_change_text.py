"""UNEBA: the apprentices, and the pay when the level, the job or the firm changes.

CCNL 2023-2025, the text UNEBA publishes (sha256 5d70e03494dc0a1c...), PDF pages.
March 2026: 4S 1,542.86 and 28.41, 4 1,493.89, 3 1,628.56, 5 1,432.66.

- Art. 22 (pp. 34-37): "tra i livelli 2° e 6° compresi", 85% and 90% of the
  minimo conglobato, halves of 36 months (2, 3S, 3), 24 (4S, 4) or 18 (5S, 5,
  6); the period "non è considerato utile" for the increments.  The OSS "di
  livello 4S viene ridotta a 18 mesi"; All. 4 (p. 107) gives the same 18 months
  to the OSS of level 4 (declared reading).
- Art. 37 (pp. 47-49): the operatore generico di assistenza passes from 5 to 5S
  and the medico specialista from 2 to 1 past 24 months.
- Art. 38 (p. 50): higher duties take "trattamento corrispondente alla nuova
  attività svolta"; 10 to 20 March are 10 days of 26 at 85.70 a month more.
- Art. 40 (p. 50): the promoted worker keeps what exceeds the minimo of the new
  level "come assegno ad personam non assorbibile".
- Art. 41 (p. 51): an unfit worker put at a lower level keeps "ad personam" the
  "trattamento economico di fatto goduto".
- Art. 5 (pp. 17-18): from another CCNL the pay is kept with increments, then a
  superminimo; the hours past 38 are paid "a titolo di ad personam", those under
  them withheld.  From 40 hours, two weekly hours are 1,542.86 x 2 / 38 = 81.20.
- Art. 75 (p. 81): a new contractor keeps "gli scatti di anzianità già maturati".
- Art. 19 (p. 29): the agency worker has "parità retributiva".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("uneba-uneba")

_CCNL, _HIRED = "uneba-uneba", date(2023, 9, 1)


def _run(level: str, **worker: object) -> PeriodResult:
    fields: dict[str, object] = {"employment_period": EmploymentPeriod(_HIRED)}
    fields |= {"ccnl_id": _CCNL, "level_code": level} | worker
    return commercio_run(**fields)  # type: ignore[arg-type]


def _kept(code: str, monthly: str) -> dict[str, object]:
    element = IndividualElement(code=code, monthly=Decimal(monthly), absorbable=False)
    return {"individual_elements": (element,)}


@pytest.mark.parametrize(
    ("level", "track", "elapsed", "pay"),
    [
        ("2", None, 0, "1550.82"),
        ("2", None, 17, "1550.82"),
        ("2", None, 18, "1642.04"),
        ("3S", None, 18, "1520.80"),
        ("3", None, 17, "1384.28"),
        ("4S", "standard_24", 11, "1311.43"),
        ("4S", "standard_24", 12, "1388.57"),
        ("4", "standard_24", 12, "1344.50"),
        ("5S", None, 9, "1322.48"),
        ("5", None, 8, "1217.76"),
        ("5", None, 9, "1289.39"),
        ("6", None, 8, "1155.32"),
        ("6", None, 9, "1223.28"),
        ("4S", "oss", 8, "1311.43"),
        ("4S", "oss", 9, "1388.57"),
        ("4", "oss", 9, "1344.50"),
        ("4", "oss", 18, "1493.89"),
    ],
)
def test_an_apprentice_is_paid_a_share_and_no_increment(
    level: str, track: str | None, elapsed: int, pay: str
) -> None:
    """The month after ``elapsed``, thirty from the hiring: no increment."""
    apprentice = Apprentice(months_elapsed=elapsed, track=track)
    result = _run(level, contract_type=apprentice)

    assert result.period_gross == Decimal(pay)
    assert amounts(result, "seniority") == []


@pytest.mark.parametrize("level", ["Q", "1"])
def test_the_levels_without_an_apprenticeship(level: str) -> None:
    """Above level 2 the run stops."""
    with pytest.raises(OutOfScopeError, match="no apprenticeship track"):
        _run(level, contract_type=Apprentice(months_elapsed=0))


@pytest.mark.parametrize(("level", "to"), [("5", "5S"), ("2", "1")])
def test_the_passages_after_24_months(level: str, to: str) -> None:
    """The job decides, so the run gives a notice; not before the months."""

    def notices(hired: date) -> list[str]:
        result = _run(level, employment_period=EmploymentPeriod(hired))
        found = (i for i in result.issues if i.code == "level_passage_reached")
        return [i.message for i in found]

    (notice,) = notices(date(2024, 3, 1))
    assert f"from level {level} to level {to} after 24 months" in notice
    assert notices(date(2024, 4, 1)) == []


def test_the_days_of_the_higher_duties_are_paid_at_their_level() -> None:
    """Eight days, ten at level 3 and eight, each a 26th rounded to the cent.

    474.73 + 626.37 + 474.73.
    """
    period = PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id=_CCNL,
            level_code="4S",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(_HIRED),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            roles=frozenset(),
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        facts=PeriodFacts(),
        opening_state=fresh_tax_year(2026),
    )
    split = tuple(
        MonthSegment(date(2026, 3, day), level)
        for day, level in ((1, "4S"), (10, "3"), (21, "4S"))
    )
    result = calculate_period(
        period.calculation_request(month_segments=split),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    assert amounts(result, "base_salary") == [Decimal("1575.83")]


@pytest.mark.parametrize(
    ("level", "worker", "pay"),
    [
        ("3", {}, "1628.56"),
        ("3", _kept("ad_personam_promozione", "71.44"), "1700.00"),
        ("5", _kept("retribuzione_conservata", "110.20"), "1542.86"),
        ("4S", _kept("superminimo_passaggio_ccnl", "57.14"), "1600.00"),
        ("4S", _kept("ad_personam_orario", "81.20"), "1624.06"),
    ],
    ids=["promotion", "above-the-minimo", "unfit", "other-ccnl", "from-40-hours"],
)
def test_the_pay_kept_at_a_change(
    level: str, worker: dict[str, object], pay: str
) -> None:
    """The minimo of the new level and what the worker keeps beside it."""
    assert _run(level, **worker).period_gross == Decimal(pay)


def test_a_new_contractor_keeps_the_increments() -> None:
    """Hired on 1 March 2026 with the service from January 2023: one."""
    result = _run(
        "4S",
        employment_period=EmploymentPeriod(date(2026, 3, 1)),
        seniority=SeniorityFact.since(
            date(2023, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    )

    assert amounts(result, "seniority") == [Decimal("28.41")]


def test_an_unknown_hire_date_is_read_from_the_service() -> None:
    """110 months of service in March 2026 start before the 2020 text: 79."""
    service = SeniorityFact.since(date(2017, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    result = _run("4S", employment_period=None, seniority=service)

    assert amounts(result, "seniority") == [Decimal("56.82")]
