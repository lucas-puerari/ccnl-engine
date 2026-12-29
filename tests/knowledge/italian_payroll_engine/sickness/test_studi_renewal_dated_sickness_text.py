"""Studi renewal arts. 120-121, pp. 14-15, signing-day sick-pay rate.

The extra 90 days (181-270) reach 100% from signing; before signing
an existing serious illness pays 70% on days 241-270. At EUR 10/day,
December 3 pays EUR 7 and December 4 pays EUR 10, a EUR 3/day change.
The signing date is supplied by the task, not printed on the image.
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


@pytest.mark.census("studi-professionali-confprofessioni")
def test_day_before_and_day_of_signature_in_the_same_illness() -> None:
    """Days 241-244 span December 1-4: EUR 7, 7, 7, 10."""
    ccnl = with_sickness_in_force(
        load_ccnl("studi-professionali-confprofessioni"), PeriodId(2026, 12)
    )
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.sickness_rules
    assert rules is not None
    first = date(2026, 12, 1) - timedelta(days=240)
    episode = SicknessEpisode("serious", first, date(2026, 12, 5), serious_illness=True)
    year = YearTreatment(rules, episode, (), SicknessWorker(), lambda _: Decimal(1))
    for number, day, expected in (
        (241, date(2026, 12, 1), "0.7"),
        (243, date(2026, 12, 3), "0.7"),
        (244, date(2026, 12, 4), "1"),
    ):
        got = year.day(number, day)
        assert not got.beyond_comporto
        assert got.rate == Decimal(expected)


@pytest.mark.census("studi-professionali-confprofessioni")
def test_december_pays_three_old_days_and_one_new_day() -> None:
    """At EUR 1,770.37/26, 3 x 70% = EUR 143; plus 100% = EUR 211.09."""
    episode = SicknessEpisode(
        "pay",
        date(2026, 4, 5),
        date(2026, 12, 4),
        serious_illness=True,
        intensive_support_disability_illness=False,
        inps_base=InpsSicknessBase(Decimal("1750.37"), Decimal(0)),
    )
    result = commercio_run(
        episode,
        month=12,
        ccnl_id="studi-professionali-confprofessioni",
        level_code="3",
        category=WorkerCategory.IMPIEGATO,
    )
    paid = [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0_intg")
    ]
    assert paid == [Decimal("211.09")]


@pytest.mark.census("studi-professionali-confprofessioni")
def test_old_month_and_new_month_remain_distinct() -> None:
    """Before the change day 241 pays EUR 7; after it pays EUR 10."""
    ccnl = load_ccnl("studi-professionali-confprofessioni")
    for month, expected in ((11, "0.7"), (12, "1")):
        work = with_sickness_in_force(ccnl, PeriodId(2026, month)).work_rules
        assert work is not None
        rules = work.sickness_rules
        assert rules is not None
        day = date(2026, month, 20)
        first = day - timedelta(days=240)
        episode = SicknessEpisode("S", first, day, serious_illness=True)
        year = YearTreatment(rules, episode, (), SicknessWorker(), lambda _: Decimal(1))
        assert year.day(241, day).rate == Decimal(expected)
