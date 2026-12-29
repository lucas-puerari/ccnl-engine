"""Studi renewal arts. 120 c. 3 and 121, p. 15, certified disability.

The image reads "360 (180 più 90 più 90) giorni" of protection and
"300 giorni per i casi di cui all'art. 120, comma 3" of employer top-up.
At a EUR 10 daily wage, day 300 pays EUR 10, days 301-360 EUR 0
from the employer, and day 361 has no job protection. The insurer's own
indemnity is separately determined. A generic certified-disability role is
not certification that this sickness is directly attributable to the condition.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import InpsSicknessBase
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_in_force
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def _treatment(qualified: bool | None, *, month: int = 12) -> YearTreatment:
    """Return a 361-day episode, crossing signing when month is December.

    Returns:
        The treatment under the selected monthly rule.
    """
    ccnl = with_sickness_in_force(
        load_ccnl("studi-professionali-confprofessioni"), PeriodId(2026, month)
    )
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.sickness_rules
    assert rules is not None
    first = date(2026, 1, 1) if month == 11 else date(2026, 4, 5)
    episode = SicknessEpisode(
        "certified",
        first,
        first + timedelta(days=360),
        serious_illness=True,
        intensive_support_disability_illness=qualified,
    )
    return YearTreatment(rules, episode, (), SicknessWorker(), lambda _: Decimal(1))


@pytest.mark.census("studi-professionali-confprofessioni")
def test_protected_and_paid_limits() -> None:
    """Day 270: EUR 10; 300: EUR 10; 301-360: EUR 0; 361: no protection."""
    year = _treatment(True)
    first = year.episode.started_on
    for number, beyond, rate in (
        (270, False, "1"),
        (271, False, "1"),
        (300, False, "1"),
        (301, False, "0"),
        (360, False, "0"),
        (361, True, "1"),
    ):
        day = year.day(number, first + timedelta(days=number - 1))
        assert (day.beyond_comporto, day.rate if not beyond else Decimal(1)) == (
            beyond,
            Decimal(rate),
        )
    for fact in (None, False):
        other = _treatment(fact)
        assert other.day(271, first + timedelta(days=270)).beyond_comporto


@pytest.mark.census("studi-professionali-confprofessioni")
def test_december_run_pays_the_first_added_day_only_with_certification() -> None:
    """At EUR 1,770.37/26, December 30 adds EUR 68.09 to employer pay."""
    paid = []
    for qualified in (False, True):
        episode = SicknessEpisode(
            "sick",
            date(2026, 4, 4),
            date(2026, 12, 31),
            serious_illness=True,
            intensive_support_disability_illness=qualified,
            inps_base=InpsSicknessBase(Decimal("1750.37"), Decimal(0)),
        )
        result = commercio_run(
            episode,
            month=12,
            ccnl_id="studi-professionali-confprofessioni",
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
        )
        paid.append(
            next(
                item.amount
                for item in result.pay_items
                if item.item_id.endswith("_evt0_intg")
            )
        )
    assert paid == [Decimal("1641.00"), Decimal("1709.09")]
    assert paid[1] - paid[0] == Decimal("68.09")


@pytest.mark.census("studi-professionali-confprofessioni")
def test_protected_unpaid_days_stay_unpaid_on_a_holiday() -> None:
    """December 8 is day 308; holiday pay cannot exceed the day-300 cap."""
    episode = SicknessEpisode(
        "sick",
        date(2026, 2, 4),
        date(2026, 12, 31),
        serious_illness=True,
        intensive_support_disability_illness=True,
        inps_base=InpsSicknessBase(Decimal("1750.37"), Decimal(0)),
    )
    result = commercio_run(
        episode,
        month=12,
        ccnl_id="studi-professionali-confprofessioni",
        level_code="3",
        category=WorkerCategory.IMPIEGATO,
    )
    assert not any(item.item_id.endswith("_evt0_intg") for item in result.pay_items)


@pytest.mark.census("studi-professionali-confprofessioni")
def test_before_signature_the_disability_extension_does_not_apply() -> None:
    """Without a December 4 clause day 271 is past the 270-day limit."""
    year = _treatment(True, month=11)
    assert year.day(271, year.episode.started_on + timedelta(days=270)).beyond_comporto


@pytest.mark.census("studi-professionali-confprofessioni")
@pytest.mark.parametrize(
    ("first", "last", "asked"),
    [
        (date(2026, 12, 9), date(2026, 12, 11), False),
        (date(2026, 6, 20), date(2026, 12, 16), False),
        (date(2026, 6, 19), date(2026, 12, 16), True),
    ],
)
def test_the_certification_is_asked_only_past_the_ordinary_limit(
    first: date, last: date, asked: bool
) -> None:
    """Three days of influenza never ask it: day 180 does not, day 181 does."""
    result = commercio_run(
        SicknessEpisode(
            "sick",
            first,
            last,
            inps_base=InpsSicknessBase(Decimal("1750.37"), Decimal(0)),
        ),
        month=12,
        ccnl_id="studi-professionali-confprofessioni",
        level_code="3",
        category=WorkerCategory.IMPIEGATO,
    )
    codes = {issue.code for issue in result.issues}
    assert ("sickness_intensive_support_unknown" in codes) is asked
