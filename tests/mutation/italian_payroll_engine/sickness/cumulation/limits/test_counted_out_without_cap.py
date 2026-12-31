"""Hospital stays left out of the counts by a CCNL with no convalescence cap.

Esercizi cinematografici art. 64 leaves the stays out of both counts but
sets no convalescence: a stated convalescence after the stay still counts.
"""

from datetime import date

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.limits.rules import counted_out
from italian_payroll_engine.sickness.models import SicknessEpisode


def test_only_the_stay_is_left_out_without_a_cap() -> None:
    """A 3-day stay and a 10-day convalescence: 3 days out, not 13."""
    work = load_ccnl("esercizi-cinematografici-anec").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    cumulation = work.sickness_rules.cumulation
    assert cumulation is not None
    assert cumulation.convalescence_max_days is None
    episode = SicknessEpisode(
        "stay",
        date(2026, 3, 1),
        date(2026, 3, 13),
        hospital_stays=((date(2026, 3, 1), date(2026, 3, 3)),),
        convalescence=((date(2026, 3, 4), date(2026, 3, 13)),),
    )

    assert counted_out(cumulation, (episode,), date(2026, 3, 1), date(2026, 3, 13)) == 3
