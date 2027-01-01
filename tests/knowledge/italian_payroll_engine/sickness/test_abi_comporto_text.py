"""Signed coordinated CCNL art. 66, PDF pp. 172-173.

The first sickness band keeps six months of full pay (180 convention days);
the optional 48-month count keeps eight months (240 days). For an employee
at 11 years the corresponding amounts are 360 and 420 days. Paragraph 4
increases them by half for a certified severe disability (540 and 630 days);
paragraph 5 doubles them for an oncological illness (720 and 840 days).
Each ten days inside these limits, at EUR 100 a day, is EUR 1,000 gross.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.counting.rules import with_window_counting
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import classify_days
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("bancari-abi")

_START = date(2026, 1, 1)
_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="test fixture"),),
)


def _ten_days(
    months: int,
    first: int,
    *,
    window: bool = False,
    kind: SeriousIllnessKind | None = None,
    dialysis: bool = False,
) -> Decimal:
    """Calculate ten days entirely within a band without an INPS indemnity.

    Returns:
        Gross euros for the ten days.
    """
    agreement = with_window_counting(load_ccnl("bancari-abi"), window)
    work = agreement.work_rules
    assert work is not None
    assert work.sickness_rules is not None
    pay = SickPayRules(
        inps=_INPS,
        inps_cover=False,
        ccnl=work.sickness_rules,
        worker=SicknessWorker(
            seniority=SeniorityFact(months, _START, SenioritySource.EMPLOYER_RECORDS)
        ),
    )
    episode = SicknessEpisode(
        "illness",
        _START,
        _START + timedelta(days=999),
        serious_illness_kind=kind,
        excluded_comporto_days=(
            tuple(_START + timedelta(days=n) for n in range(10, 20))
            if dialysis
            else None
        ),
    )
    span = (_START + timedelta(days=first - 1), _START + timedelta(days=first + 8))
    segments = classify_days(episode, span, SicknessHistory(), pay)
    return sum(
        (
            segment.worker_rate
            * Decimal(100)
            * ((segment.last - segment.first).days + 1)
            for segment in segments
        ),
        Decimal(0),
    )


def test_ordinary_six_months_of_full_pay() -> None:
    """Art. 66 c. 1: days 171-180 at EUR 100 each give EUR 1,000."""
    assert _ten_days(0, 171) == Decimal(1000)


def test_rolling_eight_months_of_full_pay() -> None:
    """Art. 66 c. 2: days 231-240 give EUR 1,000 on the 48-month election."""
    assert _ten_days(0, 231, window=True) == Decimal(1000)


def test_severe_disability_one_and_a_half_times() -> None:
    """Art. 66 c. 4: at 11 years, days 531-540 give EUR 1,000."""
    assert _ten_days(132, 531, kind=SeriousIllnessKind.SEVERE_DISABILITY) == Decimal(
        1000
    )


def test_certified_aids_uses_the_serious_illness_floor() -> None:
    """Signed ABI art. 66 c. 4, pp. 172-173: 6 x 1.5 months, floored at 12.

    Days 351-360 are still paid: 10 x EUR 100 = EUR 1,000.
    """
    assert _ten_days(0, 351, kind=SeriousIllnessKind.AIDS) == Decimal(1000)


def test_certified_tuberculosis_uses_the_minimum_and_maximum() -> None:
    """Art. 66(4), pp. 172-173: 150% with bounds of 12 and 30 months.

    At EUR 100/day, the last ten protected days pay EUR 1,000 instead of
    zero: days 351-360 for six ordinary months, and 891-900 for 22 months.
    The next ten days pay zero even with the certificate.
    """
    kind = SeriousIllnessKind.TUBERCULOSIS_CARE
    for seniority, first in ((0, 351), (132, 531), (312, 891)):
        assert _ten_days(seniority, first) == Decimal(0)
        assert _ten_days(seniority, first, kind=kind) == Decimal(1000)
        assert _ten_days(seniority, first + 10, kind=kind) == Decimal(0)


def test_dialysis_days_do_not_exhaust_the_sickness_pay() -> None:
    """Art. 66 c. 6, PDF p. 173: ten dialysis days do not count.

    At EUR 100/day, days 181-190 stay in the 180 paid days after ten
    earlier treatment days are excluded: 10 x EUR 100 = EUR 1,000.
    """
    assert _ten_days(0, 181, dialysis=True) == Decimal(1000)


def test_oncology_twice_the_ordinary_period() -> None:
    """Art. 66 c. 5: at 11 years, days 711-720 give EUR 1,000."""
    assert _ten_days(132, 711, kind=SeriousIllnessKind.ONCOLOGICAL) == Decimal(1000)
