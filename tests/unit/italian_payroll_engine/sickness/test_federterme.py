"""Federterme art. 44: hand-computed employer shares on a EUR 100 net day."""

import json
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest

from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_AGREEMENT = (
    Path(__file__).resolve().parents[4]
    / "src/italian_payroll_engine/knowledge/agreement/aziende-termali-federterme.json"
)


@pytest.mark.census("aziende-termali-federterme")
def test_federterme_sickness_pay() -> None:
    """Check a EUR 100 net daily target.

    Day 4 INPS 50 + employer 50; event 3 EUR 66,
    event 4 EUR 50; event 5 waiting days EUR 0, 0, 50. Day 181
    has no employer top-up, even if INPS still pays EUR 50.  Each episode
    states it is not one of point IV (life-saving therapy, hospital stay,
    pregnancy).
    """
    data = json.loads(_AGREEMENT.read_text())
    rules = SicknessRules.model_validate(data["work_rules"]["sickness_rules"])
    net = Decimal(100)
    inps = Decimal(50)
    tier = rules.tiers[0]
    assert tier.month_from == 7

    def target(index: int) -> Decimal:
        return (
            tier.integration_rate
            if (index - 1) // 30 + 1 >= tier.month_from
            else rules.full_pay_integration_rate
        )

    earlier: list[SicknessEpisode] = []
    for ordinal in range(1, 6):
        start = date(2026, ordinal, 5)
        episode = SicknessEpisode(
            str(ordinal), start, start + timedelta(days=3), short_absence_exempt=False
        )
        treatment = YearTreatment(
            rules,
            episode,
            tuple(earlier),
            SicknessWorker(),
            target,
        )
        if ordinal in {3, 4, 5}:
            expected = {
                3: ("0.66", "0.66", "0.66"),
                4: ("0.50", "0.50", "0.50"),
                5: ("0", "0", "0.50"),
            }[ordinal]
            assert tuple(
                treatment.day(i, start + timedelta(days=i - 1)).carenza_rate
                for i in (1, 2, 3)
            ) == tuple(map(Decimal, expected))
            assert (
                tuple(net * Decimal(rate) for rate in expected)
                == {
                    3: (Decimal(66),) * 3,
                    4: (Decimal(50),) * 3,
                    5: (Decimal(0), Decimal(0), Decimal(50)),
                }[ordinal]
            )
        if ordinal == 1:
            fourth = treatment.day(4, start + timedelta(days=3))
            assert inps + max(Decimal(0), net * fourth.rate - inps) == net
        earlier.append(episode)

    start = date(2025, 1, 1)
    long = SicknessEpisode("long", start, start + timedelta(days=180))
    treatment = YearTreatment(
        rules,
        long,
        (),
        SicknessWorker(),
        target,
    )
    past = treatment.day(181, start + timedelta(days=180))
    assert max(Decimal(0), net * past.rate - inps) == 0
    assert rules.comporto_windows[0].window_months == 24
    assert rules.comporto_windows[0].comporto_days == 300


@pytest.mark.census("aziende-termali-federterme")
def test_a_point_iv_episode_is_paid_in_full_and_not_counted() -> None:
    """Art. 44 point IV: a hospital stay as third event is paid at 100%.

    Two ordinary events, then a hospital stay: its waiting days are paid in
    full, and the next ordinary event is still the third (66%).
    """
    rules = SicknessRules.model_validate(
        json.loads(_AGREEMENT.read_text())["work_rules"]["sickness_rules"]
    )
    earlier = tuple(
        SicknessEpisode(
            str(m), date(2026, m, 5), date(2026, m, 8), short_absence_exempt=False
        )
        for m in (1, 2)
    )
    stay = SicknessEpisode(
        "3", date(2026, 3, 5), date(2026, 3, 8), short_absence_exempt=True
    )
    after = SicknessEpisode(
        "4", date(2026, 4, 5), date(2026, 4, 8), short_absence_exempt=False
    )

    def rate(episode: SicknessEpisode, before: tuple[SicknessEpisode, ...]) -> Decimal:
        treatment = YearTreatment(
            rules, episode, before, SicknessWorker(), lambda _: Decimal(1)
        )
        return treatment.day(1, episode.started_on).carenza_rate

    assert rate(stay, earlier) == Decimal(1)
    assert rate(after, (*earlier, stay)) == Decimal("0.66")
