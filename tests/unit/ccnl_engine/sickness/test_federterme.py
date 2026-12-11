"""Federterme art. 44: hand-computed employer shares on a EUR 100 net day."""

import json
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from ccnl_engine.sickness.cumulation.rules import SicknessWorker
from ccnl_engine.sickness.cumulation.year.rules import YearTreatment
from ccnl_engine.sickness.integration.models import SicknessRules
from ccnl_engine.sickness.models import SicknessEpisode

_AGREEMENT = (
    Path(__file__).resolve().parents[4]
    / "src/ccnl_engine/knowledge/agreement/aziende-termali-federterme.json"
)


def test_federterme_sickness_pay() -> None:
    """Check a EUR 100 net daily target.

    Day 4 INPS 50 + employer 50; event 3 EUR 66,
    event 4 EUR 50; event 5 waiting days EUR 0, 0, 50. Day 181
    has no employer top-up, even if INPS still pays EUR 50.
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
        episode = SicknessEpisode(str(ordinal), start, start + timedelta(days=3))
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
