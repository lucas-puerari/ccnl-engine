"""Sickness episodes paid by the runs of the months they touch.

Metalmeccanico C3 operaio (INPS sector industria, so INPS covers the
worker): 2158.26 EUR a month to May 2026 and 2211.43 from June, daily
quota by 26 = 83.01 EUR, CCNL integration and carenza at 100%.  With a
seniority under three years (CCNL Federmeccanica, Sez. Quarta Titolo VI
Art. 2) the first 122 days of the treatment chain are paid in full and the
later ones at 80%, and the comporto breve is 183 days over three years.  The
integration reaches the net pay: the INPS share, free of contributions, counts
for itself / 0.9051 (the worker's rate is 9.49%).
INPS: carenza days 1-3, 50% on days 4-20, 66.66% on days 21-180.  Every
amount below is computed by hand from those rules, amounts rounded half up
to the cent.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import pytest

from italian_payroll_engine.sickness.issue.handlers import (
    episode_window_notices,
)
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory


@pytest.mark.parametrize(
    ("windows", "relapse", "limited"),
    [((), None, True), ((), "j", False), (("window",), None, False)],
    ids=["per-episode", "relapse", "windows"],
)
def test_a_per_episode_fallback_explains_which_episodes_are_not_counted(
    windows: tuple[str, ...], relapse: str | None, limited: bool
) -> None:
    """An earlier episode outside the relapse chain raises only a notice.

    No bundled CCNL counts its comporto on the episode alone any more: the
    rule is checked on terms built for it.
    """
    january = SicknessEpisode("j", date(2026, 1, 5), date(2026, 1, 9))
    march = SicknessEpisode("m", date(2026, 3, 2), date(2026, 3, 3), relapse_of=relapse)
    ccnl = SimpleNamespace(
        comporto_calendar_year=False,
        post_inps_max_episodes=None,
        comporto_windows=windows,
        comporto_by_equity=False,
        comporto_per_illness=False,
    )
    terms = SimpleNamespace(
        rules=SimpleNamespace(ccnl=ccnl),
        history=SicknessHistory((january, march)),
    )
    found = episode_window_notices(march, None, terms)  # type: ignore[arg-type]
    assert bool(found) is limited
    assert all(not issue.blocks for issue in found)
