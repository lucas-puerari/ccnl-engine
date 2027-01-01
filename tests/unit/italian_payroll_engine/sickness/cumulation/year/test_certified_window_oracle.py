"""Certified illness uses the rolling-window count, not the episode count."""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.comporto.disability.models import (
    DisabilityBand,
    DisabilityExtension,
)
from italian_payroll_engine.sickness.comporto.models import ComportoWindow
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay, SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode

_FIRST = date(2026, 1, 1)


def _treatment(certified: bool) -> YearTreatment:
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    window = ComportoWindow(
        seniority_months_from=0, comporto_days=30, window_months=12, window_days=50
    )
    extension = DisabilityExtension(
        valid_from=_FIRST,
        bands=(DisabilityBand(seniority_months_from=0, extra_days=90),),
        rate=Decimal(1),
        paid_days=300,
        protected_days=360,
    )
    rules = rules.model_copy(
        update={
            "comporto_windows": (window,),
            "max_duration_days": 270,
            "disability_extension": extension,
        }
    )
    episode = SicknessEpisode(
        "one",
        _FIRST,
        _FIRST + timedelta(days=300),
        intensive_support_disability_illness=certified,
    )
    return YearTreatment(
        rules, episode, (), SicknessWorker(), lambda _: Decimal("0.25")
    )


@pytest.mark.parametrize(
    ("certified", "index", "beyond", "rate"),
    [(True, 50, False, "1"), (False, 50, True, "0.25"), (True, 301, False, "1")],
)
def test_a_certified_rolling_window_counts_its_own_days(
    certified: bool, index: int, beyond: bool, rate: str
) -> None:
    """Window 50/ordinary 30: day 50 or episode day 301 gets EUR 1 of EUR 1.

    Without certification window day 50 is beyond 30 and earns EUR 0.25.
    On day 301 the episode has 301 days, but only 50 remain in the window;
    it is therefore still in the 300 paid days of the certified extension.
    """
    treatment = _treatment(certified)
    day = _FIRST + timedelta(days=index - 1)
    assert treatment.day(index, day) == CcnlDay(
        beyond_comporto=beyond,
        rate=Decimal(rate),
        carenza_rate=Decimal(rate) if certified else Decimal(1),
    )


def test_without_an_extension_the_protection_is_zero() -> None:
    """No disability clause gives zero extra protected days, not one."""
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    episode = SicknessEpisode("one", _FIRST, _FIRST)
    treatment = YearTreatment(
        work.sickness_rules, episode, (), SicknessWorker(), lambda _: Decimal(1)
    )
    assert treatment._protected(_FIRST) == 0
