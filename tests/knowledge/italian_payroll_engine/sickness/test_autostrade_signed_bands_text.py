"""Autostrade Art. 21, signed renewal of 26 June 2026, PDF pp. 17-18."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("autostrade-trafori")


@pytest.mark.parametrize(
    ("hire", "start", "full", "limit", "ordinary", "qualifying"),
    [
        pytest.param(
            date(2020, 1, 1),
            date(2026, 5, 4),
            183,
            365,
            "134.59",
            "153.81",
            id="up-to-ten",
        ),
        pytest.param(
            date(2014, 1, 1),
            date(2026, 4, 4),
            213,
            426,
            "139.47",
            "159.39",
            id="over-ten",
        ),
    ],
)
def test_november_full_and_reduced_bands(
    hire: date, start: date, full: int, limit: int, ordinary: str, qualifying: str
) -> None:
    """Art. 21 c. 5: transition between 2 and 3 November, both payable days.

    Level D before tax: 1334.92 + 514.29 + 10.33 + 50.61 + 16.89,
    plus seniority 72.51 or 145.02. On /26 the two gross quotas are
    2000.55/26 and 2073.06/26, no insurer offset for this clerk.
    Pay 1.75 quotas ordinary, or 2 for the reported qualifying illness.
    """
    for serious, expected in ((False, ordinary), (True, qualifying)):
        result = commercio_run(
            SicknessEpisode("s", start, date(2026, 11, 3), serious_illness=serious),
            ccnl_id="autostrade-trafori",
            level_code="D",
            month=11,
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(hire),
        )
        (decision,) = [d for d in result.decisions if d.capability == "sickness"]
        assert decision.inputs["band_full_pay_days"] == Decimal(full)
        assert decision.inputs["band_comporto_days"] == Decimal(limit)
        assert decision.inputs["employer_integration"] == Decimal(expected)


def test_waiting_days_after_probation() -> None:
    """Art. 21 c. 5: first day in probation EUR 0, second day EUR 1928/26.

    After probation both days would be EUR 148.23 in total, before tax.
    """
    result = commercio_run(
        SicknessEpisode("s", date(2026, 11, 2), date(2026, 11, 3)),
        ccnl_id="autostrade-trafori",
        level_code="D",
        month=11,
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            date(2026, 10, 1), probation_until=date(2026, 11, 2)
        ),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["absence"] == Decimal("148.23")
    assert decision.inputs["carenza_pay"] == Decimal("74.11")


@pytest.mark.parametrize(
    ("end_day", "full", "expected"),
    [(15, 7, "778.23"), (16, 14, "945.01")],
    ids=["15-day-remainder", "16-day-remainder"],
)
def test_fixed_term_pay_banks(end_day: int, full: int, expected: str) -> None:
    """Use seven full and seven reduced calendar days per rounded month.

    Thirteen payable days formerly cost EUR 1927.04 / 26 * 13. After
    rounding, pay 6 full plus 6 reduced, or 12 full plus 1 reduced.
    """
    result = commercio_run(
        SicknessEpisode("s", date(2026, 11, 2), date(2026, 11, 16)),
        ccnl_id="autostrade-trafori",
        level_code="D",
        month=11,
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 11, 1)),
        contract_type=FixedTerm(term_ends_on=date(2026, 12, end_day)),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["band_full_pay_days"] == Decimal(full)
    assert decision.inputs["band_comporto_days"] == Decimal(365)
    integration = decision.inputs["employer_integration"]
    waiting = decision.inputs["carenza_pay"]
    assert isinstance(integration, Decimal)
    assert isinstance(waiting, Decimal)
    assert integration + waiting == Decimal(expected)
