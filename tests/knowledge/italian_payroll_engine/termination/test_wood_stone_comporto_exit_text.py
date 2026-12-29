"""Employer-elected dismissal after expired sickness protection, 2014 art. 49."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
    tfr_quota,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("subsector", "level", "notice", "tfr"),
    [("legno", "D", "1791.84", "47.78"), ("lapidei", "5", "1875.75", "50.02")],
    ids=["wood", "stone"],
)
def test_employer_dismissal_after_comporto_pays_notice_and_tfr(
    subsector: str, level: str, notice: str, tfr: str
) -> None:
    """The employer attests expiry and dismisses rather than taking a resignation.

    At the March 2026 exit, the certified illness since 9 March 2025
    exceeds 365 days; employment since 2024-01-01 exceeds two years.
    The notice indemnity and accrued TFR remain due after sickness protection;
    neither is an additional sickness-day allowance.
    """
    result = terminate(
        Leaver(
            "legno-lapidei-artigianato-confartigianato",
            level,
            date(2024, 1, 1),
            WorkerCategory.IMPIEGATO,
            subsector=subsector,
        ),
        date(2026, 3, 10),
        sickness=(SicknessEpisode("certified", date(2025, 3, 9), date(2026, 3, 10)),),
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal(notice)
    assert tfr_quota(result) == Decimal(tfr)
