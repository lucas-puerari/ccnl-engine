"""Confimi sickness, Arts. 9, 23 and 48 of the signed 2021 text."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("metalmeccanico-confimi-pmi")
_NOV_2 = date(2026, 11, 2)
_NOV_3 = date(2026, 11, 3)
_HIRE = date(2025, 1, 1)


def _november(
    episode: SicknessEpisode,
    hire: date = _HIRE,
    *,
    contract_type: Apprentice | None = None,
    opening: PeriodState | None = None,
) -> PeriodResult:
    return commercio_run(
        episode,
        ccnl_id="metalmeccanico-confimi-pmi",
        level_code="3",
        month=11,
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(hire),
        contract_type=contract_type or Permanent(),
        opening=opening,
    )


@pytest.mark.parametrize(
    ("hire", "full", "short_limit", "expected"),
    [
        pytest.param(_HIRE, 122, 183, "139.43", id="junior"),
        pytest.param(date(2021, 1, 1), 153, 274, "142.89", id="middle"),
        pytest.param(date(2018, 1, 1), 214, 365, "146.37", id="senior"),
    ],
)
def test_full_then_eighty(
    hire: date, full: int, short_limit: int, expected: str
) -> None:
    """Art. 48 printed pp. 172-173: November 2 full, November 3 at 80%.

    Level 3 uninsured clerk: (2013.98 + seniority 0, 50.10 or 100.20)
    / 26 x (1 + .80). Net conversion cancels without an insurer offset.
    """
    start = _NOV_2 - timedelta(days=full - 1)
    result = _november(SicknessEpisode("s", start, _NOV_3), hire)
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["band_comporto_days"] == Decimal(short_limit)
    assert decision.inputs["employer_integration"] == Decimal(expected)


@pytest.mark.parametrize(
    ("lengths", "current", "limit"),
    [
        pytest.param((90, 90), 4, 183, id="short"),
        pytest.param((181,), 4, 274, id="single-return"),
        pytest.param((91, 92), 4, 274, id="two-long"),
        pytest.param((90, 90), 91, 274, id="prognosis"),
    ],
)
def test_confimi_prolonged_routes(
    lengths: tuple[int, ...], current: int, limit: int
) -> None:
    """The latest onset anchors the three-year window and all extension routes."""
    start = date(2026, 1, 2)
    early = date(2023, 1, 3)
    previous_end = start - timedelta(days=62 if len(lengths) == 1 else 90)
    previous = SicknessEpisode(
        "last", previous_end - timedelta(days=lengths[-1] - 1), previous_end
    )
    episodes: tuple[SicknessEpisode, ...] = (previous,)
    if len(lengths) == 2:
        episodes = (
            SicknessEpisode("old", early, early + timedelta(days=lengths[0] - 1)),
            previous,
        )
    episode = SicknessEpisode("current", start, start + timedelta(days=current - 1))
    work = load_ccnl("metalmeccanico-confimi-pmi").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    rules = work.sickness_rules
    assert rules.cumulation is not None
    treatment = CumulativeTreatment(
        rules, rules.cumulation, episode, episodes, SicknessWorker()
    )
    day = start + timedelta(days=3)
    assert treatment.window_first(day) == early
    assert treatment.comporto_count(day) == sum(lengths) + 4
    assert treatment.comporto_limit() == limit
    assert treatment.day(4, day).beyond_comporto is (limit == 183)


@pytest.mark.parametrize(("stay", "expected"), [(10, "139.43"), (11, "154.92")])
def test_qualifying_stay(stay: int, expected: str) -> None:
    """Art. 48 printed p. 173: 11 continuous days qualify, 10 do not.

    Two November quotas x EUR 2013.98/26 when both are full, otherwise 1.8.
    """
    result = _november(
        SicknessEpisode(
            "s",
            _NOV_2 - timedelta(days=121),
            _NOV_3,
            hospital_stays=((_NOV_3 - timedelta(days=stay - 1), _NOV_3),),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["employer_integration"] == Decimal(expected)


def test_hospital_full_rate_cap() -> None:
    """Art. 48 printed p. 173: stay day 61 full then 80%, /26 x 1.8."""
    result = _november(
        SicknessEpisode(
            "s",
            _NOV_2 - timedelta(days=182),
            _NOV_3,
            hospital_stays=((_NOV_2 - timedelta(days=60), _NOV_3),),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["employer_integration"] == Decimal("139.43")


def test_hospital_bank_survives_discharge() -> None:
    """Two post-discharge days use the reserved full-pay bank, not 80%."""
    result = _november(
        SicknessEpisode(
            "s",
            _NOV_2 - timedelta(days=122),
            _NOV_3,
            hospital_stays=((_NOV_2 - timedelta(days=11), _NOV_2 - timedelta(days=1)),),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["employer_integration"] == Decimal("154.92")


def test_cig_net_guarantee() -> None:
    """Art. 23 printed p. 127: EUR 90.51 comparable net / .9051 = EUR 100.

    For two November waiting days no insurer pays; regular pay was EUR 154.92.
    """
    result = _november(
        SicknessEpisode("s", _NOV_2, _NOV_3, wage_guarantee_net=Decimal("90.51"))
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["carenza_pay"] == Decimal("100.00")


def test_apprentice_waiting_pay() -> None:
    """Art. 9 printed p. 72: first-step apprentice EUR 1634.52/26 x 2."""
    result = _november(
        SicknessEpisode("s", _NOV_2, _NOV_3),
        date(2026, 1, 1),
        contract_type=Apprentice(
            11,
            programme_months=36,
            training_ends_on=date(2028, 12, 31),
            hired_on_unemployment_benefit=False,
        ),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["carenza_pay"] == Decimal("125.73")


def _with_history(*earlier: SicknessEpisode) -> PeriodState:
    zero = PeriodState.zero()
    return replace(zero, accrual=replace(zero.accrual, sickness_episodes=earlier))


@pytest.mark.parametrize(("count", "expected"), [(3, "102.25"), (4, "77.46")])
def test_repeated_short_events(count: int, expected: str) -> None:
    """Art. 48 printed p. 173: EUR 2013.98/26 x two x 66% or 50%."""
    earlier = tuple(
        SicknessEpisode(
            str(month),
            date(2026, month, 5),
            date(2026, month, 6),
            short_absence_exempt=False,
        )
        for month in range(1, count + 1)
    )
    result = _november(
        SicknessEpisode("s", _NOV_2, _NOV_3, short_absence_exempt=False),
        opening=_with_history(*earlier),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["carenza_pay"] == Decimal(expected)


@pytest.mark.parametrize(("gap", "expected"), [(60, "123.94"), (61, "154.92")])
def test_restart_after_sixty_one_days(gap: int, expected: str) -> None:
    """Art. 48 printed p. 173: EUR 2013.98/26 x two at 80% or 100%."""
    end = _NOV_2 - timedelta(days=gap + 1)
    earlier = SicknessEpisode("p", end - timedelta(days=121), end)
    result = _november(
        SicknessEpisode("s", _NOV_2, _NOV_3), opening=_with_history(earlier)
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["carenza_pay"] == Decimal(expected)


@pytest.mark.parametrize(
    ("hire", "protected_days", "expected"),
    [
        pytest.param(date(2025, 1, 1), 274 + 30, "128.51", id="junior"),
        pytest.param(date(2022, 1, 1), 411 + 45, "130.05", id="middle"),
        pytest.param(date(2018, 1, 1), 548 + 60, "133.14", id="senior"),
    ],
)
def test_2027_disability_extension(
    hire: date, protected_days: int, expected: str
) -> None:
    """Renewal 2026 p. 18: two payable days at 80%, next day zero.

    Use EUR 2063.18 plus seniority EUR 25.05, 50.10 or 100.20, /26.
    November 1 and 2 of 2027 are within the addition to the prolonged tier.
    """
    last = date(2027, 11, 2)
    episode = SicknessEpisode(
        "s", last - timedelta(days=protected_days - 1), last + timedelta(days=1)
    )
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 11),
            payment_date=date(2027, 11, 27),
            employment=Employment(
                ccnl_id="metalmeccanico-confimi-pmi",
                level_code="3",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hire),
                seniority=SeniorityFact.since(hire, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset({"certified_disability"}),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=(episode,)),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert f":beyond_comporto:index={protected_days + 1}:" in str(
        decision.inputs["segments"]
    )
    assert decision.inputs["employer_integration"] == Decimal(expected)
