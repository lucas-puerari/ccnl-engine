"""AFAM sickness follows the 2005 contract and the 2024 probation clause.

CCNL 16 February 2005 art. 11(8)-(9), p. 11, and CCNL 18 January 2024
art. 167(3)-(4), p. 196. For a fixed salary of EUR 100 a day,
days 270 and 271 of permanent illness pay 100 and 90;
days 360 and 361 pay 90 and 50; day 540 pays 50.
In probation the same rates apply. A certified therapy day after 360 days
of ordinary illness instead pays 100 and is not counted.

For a new Assistant in March 2026, the monthly tabellare is 1,698.52
(2025-2027 Table D2, p. 32), the CIA 126.98 (2022-2024 Table D6,
p. 65). Ten sick days cost (1,698.52 + 126.98) / 30 x 10 = 608.50;
the sick pay is 1,698.52 / 30 x 10 = 566.17. Accessory pay lost
under art. 71 D.L. 112/2008: 126.98 / 30 x 10 = 42.33.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import classify_days
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("afam-aran")
_START = date(2026, 1, 1)
_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=600, rate=Decimal("0.5"))],
    annual_max_days=600,
    coverage=(SickPayCoverage(covered=True, source="test: no INPS cover"),),
)


def _pay(day_number: int, *, probation: bool = False, therapy: bool = False) -> Decimal:
    ccnl = load_ccnl("afam-aran")
    rules = with_sickness_variant(ccnl, None, Permanent()).work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    worker = SicknessWorker(
        probation_until=date(2027, 12, 31) if probation else None,
    )
    pay = SickPayRules(
        inps=_INPS, inps_cover=False, ccnl=rules.sickness_rules, worker=worker
    )
    day = _START + timedelta(days=day_number - 1)
    episode = SicknessEpisode(
        "illness",
        _START,
        day,
        excluded_comporto_days=(day,) if therapy else None,
    )
    segments = classify_days(episode, (day, day), SicknessHistory(), pay)
    return sum((s.worker_rate * 100 for s in segments), Decimal(0))


@pytest.mark.parametrize(
    ("day", "expected"), [(270, 100), (271, 90), (360, 90), (361, 50), (540, 50)]
)
def test_permanent_tiers_and_probation(day: int, expected: int) -> None:
    """The probationary worker retains each ordinary sickness tier."""
    assert _pay(day) == expected
    assert _pay(day, probation=True) == expected


def test_certified_therapy_keeps_full_pay() -> None:
    """Certified therapy receives full pay outside the rolling count."""
    assert _pay(361, therapy=True) == 100


@pytest.mark.parametrize(
    ("last", "lost"), [(15, "42.33"), (22, "88.89")], ids=["ten_days", "fifteen_days"]
)
def test_short_technical_illness_retains_cia_after_day_ten(
    last: int, lost: str
) -> None:
    """2005 art. 11 c. 8(a), PDF p. 11: 10 weekdays in 14 calendar days.

    For a 14-day illness from March 2, the first ten lose CIA
    (EUR 126.98 x 10/30 = EUR 42.33); days 11-14 retain EUR 16.93
    (EUR 126.98 x 4/30), unlike a cut of EUR 59.26 over all 14 days.
    From March 2 to 22 the working days are 15, no longer "inferiori a 15":
    CIA is lost for all 21 days, EUR 126.98 x 21/30 = EUR 88.89.
    """
    result = commercio_run(
        SicknessEpisode("march", date(2026, 3, 2), date(2026, 3, last)),
        ccnl_id="afam-aran",
        level_code="ASSISTENTE",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    sick = sum(
        (item.amount for item in result.pay_items if item.kind == "sickness_item"),
        Decimal(0),
    )
    withheld = sum(
        (item.amount for item in result.pay_items if item.kind == "absence_deduction"),
        Decimal(0),
    )
    assert withheld - sick == Decimal(lost)


def test_first_ten_days_leave_out_accessory_pay() -> None:
    """Art. 71 of D.L. 112/2008 excludes CIA from the first ten sick days."""
    result = commercio_run(
        SicknessEpisode("march", date(2026, 3, 2), date(2026, 3, 11)),
        ccnl_id="afam-aran",
        level_code="ASSISTENTE",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    sick = sum(
        (item.amount for item in result.pay_items if item.kind == "sickness_item"),
        Decimal(0),
    )
    withheld = sum(
        (item.amount for item in result.pay_items if item.kind == "absence_deduction"),
        Decimal(0),
    )
    assert sick == Decimal("566.17")
    assert withheld == Decimal("608.50")
    assert withheld - sick == Decimal("42.33")
