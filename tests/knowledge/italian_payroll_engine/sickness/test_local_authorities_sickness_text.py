"""Local Authorities, CCNL 2022-2024 Arts. 30, 33 and 36, PDF pp. 42, 44-45, 50-51.

The 2025-2027 Arts. 28 and 32 (PDF pp. 36, 42-43) retain the protected
therapy and medical visit formulas. The March 2026 Istruttore earns
2,019.63 salary plus 32.06 compartment allowance. One day is 78.91
including the allowance, and the ordinary first-day cut is 32.06/26 = 1.23.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import MedicalVisitEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    WorkerCategory,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-locali-aran")

_MARCH = date(2026, 3, 2)


def _run(
    event: SicknessEpisode | MedicalVisitEvent, day: date = _MARCH
) -> PeriodResult:
    """Use the local Istruttore's fixed-pay chain.

    Returns:
        The payslip for the month of the event.
    """
    return commercio_run(
        event,
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        month=day.month,
    )


def _amounts(result: PeriodResult, kind: str) -> list[Decimal]:
    """Return the absence postings for the requested item kind.

    Returns:
        The amounts of items with that kind.
    """
    return [item.amount for item in result.pay_items if item.kind == kind]


@pytest.mark.parametrize(
    ("day_index", "paid", "gross"),
    [(270, "78.91", "2051.69"), (540, "39.46", "2012.24"), (541, None, "1972.78")],
    ids=["last-full-day", "last-half-pay-day", "unpaid-extension"],
)
def test_ordinary_sickness_boundaries(
    day_index: int, paid: str | None, gross: str
) -> None:
    """Art. 36(11), p. 51: round the day quota, then pay the band share."""
    result = _run(
        SicknessEpisode("ordinary", _MARCH - timedelta(days=day_index - 1), _MARCH)
    )
    assert _amounts(result, "absence_deduction") == [Decimal("78.91")]
    assert _amounts(result, "sickness_item") == (
        [] if paid is None else [Decimal(paid)]
    )
    assert gross_before_public_tfr(result, paid=True) == Decimal(gross)


@pytest.mark.parametrize("day", [_MARCH, date(2026, 11, 2)], ids=["art-30", "art-28"])
def test_certified_therapy_pays_full_even_at_the_ordinary_cutoff(day: date) -> None:
    """Day 541 would pay zero; certified therapy instead pays the full 78.91."""
    event = SicknessEpisode(
        "certified-therapy",
        day - timedelta(days=540),
        day,
        excluded_comporto_days=(day,),
    )
    result = _run(event, day)
    assert _amounts(result, "absence_deduction") == [Decimal("78.91")]
    assert _amounts(result, "sickness_item") == [Decimal("78.91")]
    assert gross_before_public_tfr(result, paid=True) == Decimal("2051.69")
    assert not any(i.code == "sickness_beyond_comporto" for i in result.issues)


def test_ordinary_comporto_looks_back_from_the_start_of_the_episode() -> None:
    """Art. 36(1), p. 50: 1 + 537 prior days + 3 current = 541, not 540."""
    oldest = date(2023, 3, 1)
    middle = date(2024, 1, 1)
    opening = PeriodState(
        accrual=EmploymentAccrualState(
            sickness_episodes=(
                SicknessEpisode("oldest", oldest, oldest),
                SicknessEpisode("middle", middle, middle + timedelta(days=536)),
            ),
            sickness_known_from=date(2023, 2, 1),
        )
    )
    result = commercio_run(
        SicknessEpisode("current", date(2026, 2, 28), date(2026, 3, 2)),
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        opening=opening,
    )
    assert _amounts(result, "absence_deduction") == [Decimal("78.91")]
    assert not _amounts(result, "sickness_item")
    assert gross_before_public_tfr(result, paid=True) == Decimal("1972.78")


@pytest.mark.parametrize(
    ("exit_day", "payment"),
    [(None, "1562.44"), (2, "78.91")],
    ids=["full-pay-floor", "term-expiry"],
)
def test_fixed_term_preserves_first_two_months_within_the_paid_period(
    exit_day: int | None, payment: str
) -> None:
    """Art. 52(1)(b), p. 71: 100 paid days scale the tiers; the floor is 59.

    March: (8 full + 7 x .9 + 11 x .5) x 2,051.69/26 = 1,562.44.
    Exit on March 2: one priced workday at 2,051.69/26 = 78.91.
    """
    ended = None if exit_day is None else date(2026, 3, exit_day)
    result = commercio_run(
        SicknessEpisode(
            "term", date(2026, 1, 11), date(2026, 3, 31), prior_worked_days=100
        ),
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        contract_type=FixedTerm(term_ends_on=ended or date(2026, 6, 30)),
        employment_period=EmploymentPeriod(date(2025, 9, 1), ended),
    )
    assert _amounts(result, "sickness_item") == [Decimal(payment)]
    assert not any(i.code == "sickness_fixed_term_proportion" for i in result.issues)


@pytest.mark.parametrize(
    ("worked", "first_day", "payment"),
    [(360, 210, "1846.52"), (360, 301, "1025.85"), (180, 181, None)],
    ids=["nine-tenths", "half", "past-the-days-worked"],
)
def test_fixed_term_is_paid_for_the_days_worked_up_to_eighteen_months(
    worked: int, first_day: int, payment: str | None
) -> None:
    """Art. 52(1)(b2-b3), p. 71: the ceiling is Art. 36(1), eighteen months.

    360 days worked in the year before pay 360 days: 360 x 9/18 = 180 in
    full, 360 x 3/18 = 60 at 90% (181-240), 360 x 6/18 = 120 at 50%
    (241-360). All March sick, days 210-240: 2,051.69 x .9 = 1,846.52;
    days 301-331: 2,051.69 x .5 = 1,025.85. With 180 days worked D.L.
    463/1983 art. 5 ends the pay on day 180.
    """
    march = date(2026, 3, 1)
    result = commercio_run(
        SicknessEpisode(
            "term",
            march - timedelta(days=first_day - 1),
            date(2026, 3, 31),
            prior_worked_days=worked,
        ),
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        contract_type=FixedTerm(term_ends_on=date(2026, 12, 31)),
        employment_period=EmploymentPeriod(date(2024, 3, 1), None),
    )
    assert _amounts(result, "absence_deduction") == [Decimal("2051.69")]
    assert _amounts(result, "sickness_item") == (
        [] if payment is None else [Decimal(payment)]
    )


def test_hourly_visit_keeps_the_compartment_allowance() -> None:
    """A two-hour visit spends the last two hours and cuts no monthly pay."""
    result = _run(MedicalVisitEvent(_MARCH, hours=Decimal(2), used_hours=Decimal(16)))
    assert any(d.reason_code == "medical_visit_hourly" for d in result.decisions)
    assert not any(i.code.startswith("medical_visit_hours_") for i in result.issues)
    assert gross_before_public_tfr(result, paid=True) == Decimal("2051.69")


def test_full_day_visit_loses_one_accessory_quota() -> None:
    """A 7.2-hour day leaves 2,051.69 - 78.91 + 77.68 = 2,050.46."""
    result = _run(
        MedicalVisitEvent(_MARCH, daily_hours=Decimal("7.2"), used_hours=Decimal(10))
    )
    assert any(d.reason_code == "medical_visit_daily" for d in result.decisions)
    assert _amounts(result, "absence_deduction") == [Decimal("78.91")]
    assert _amounts(result, "sickness_item") == [Decimal("77.68")]
    assert gross_before_public_tfr(result, paid=True) == Decimal("2050.46")


def test_probation_keeps_the_ordinary_sickness_pay() -> None:
    """2022-2024 Art. 21(5), p. 32: "stesso trattamento economico".

    One day of sickness in probation: 78.91 off, 77.68 paid, 1.23 lost.
    """
    result = commercio_run(
        SicknessEpisode("probation", _MARCH, _MARCH),
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), probation_until=date(2026, 6, 30)
        ),
    )
    assert _amounts(result, "absence_deduction") == [Decimal("78.91")]
    assert _amounts(result, "sickness_item") == [Decimal("77.68")]


@pytest.mark.parametrize(
    ("code", "last", "deduction", "paid"),
    [
        ("posizione_eq", 2, "117.37", "77.68"),
        ("posizione_eq_ente_utilizzatore", 2, "117.37", "77.68"),
        ("maggiorazione_posizione_eq", 2, "117.37", "77.68"),
        ("tempo_potenziato_ridotto", 2, "117.37", "77.68"),
        ("ria", 2, "117.37", "116.14"),
        ("posizione_eq", 13, "1291.10", "933.85"),
    ],
    ids=["position", "second-authority", "supplement", "extended", "ria", "day-11"],
)
def test_position_pay_is_out_in_the_first_ten_days(
    code: str, last: int, deduction: str, paid: str
) -> None:
    """Art. 36(11)(a), pp. 50-51: no "compenso accessorio" up to the tenth day.

    With 1,000 a month a day is 3,051.69/26 = 117.37; without the two
    allowances 2,019.63/26 = 77.68. The RIA is fixed pay and stays: 116.14.
    From 2 to 13 March there are eleven working days: nine in the first ten
    days at 77.68 and, from the eleventh day, two at 117.37 (933.85 after the
    cents of the two lines).
    """
    result = commercio_run(
        SicknessEpisode("ordinary", _MARCH, date(2026, 3, last)),
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        individual_elements=(IndividualElement(code, Decimal(1000)),),
    )
    assert _amounts(result, "absence_deduction") == [Decimal(deduction)]
    assert sum(_amounts(result, "sickness_item")) == Decimal(paid)
