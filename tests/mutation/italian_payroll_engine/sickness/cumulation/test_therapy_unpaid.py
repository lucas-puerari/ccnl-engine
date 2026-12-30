"""Hand oracles: the therapy days that keep the job but not the pay.

Ceramica sanitaria art. 37, band up to three years: comporto 243 days, 50%
from day 184.  400 therapy days are left out of the comporto up to 243: the
job is kept up to day 486, the pay stops after day 243 (the count without
the therapy days); without ``therapy_unpaid`` the 50% runs to day 486.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_START = date(2026, 1, 1)
_EPISODE = SicknessEpisode(
    "a",
    _START,
    _START + timedelta(days=599),
    excluded_comporto_days=tuple(_START + timedelta(days=n) for n in range(400)),
    serious_illness=True,
)


def _cumulation() -> SicknessCumulation:
    rules = load_ccnl("ceramica-sanitaria-stoviglieria-confindustria").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.cumulation is not None
    return rules.sickness_rules.cumulation


def _rates(*, unpaid: bool) -> list[tuple[Decimal, Decimal, bool]]:
    rules = load_ccnl("ceramica-sanitaria-stoviglieria-confindustria").work_rules
    assert rules is not None
    sick = rules.sickness_rules
    assert sick is not None
    cumulation = _cumulation().model_copy(update={"therapy_unpaid": unpaid})
    treatment = CumulativeTreatment(sick, cumulation, _EPISODE, (), SicknessWorker())
    days = (243, 244, 486, 487)
    return [
        (d.rate, d.carenza_rate, d.beyond_comporto)
        for n in days
        if (d := treatment.day(n, _START + timedelta(days=n - 1)))
    ]


def test_the_bundle_leaves_the_therapy_days_unpaid() -> None:
    """Ceramica sanitaria sets the flag."""
    assert _cumulation().therapy_unpaid


def test_unpaid_from_the_day_after_the_comporto_without_the_therapy() -> None:
    """Day 243 at 50%, days 244-486 unpaid within the comporto, 487 past it."""
    half, nothing = Decimal("0.50"), Decimal(0)
    assert _rates(unpaid=True) == [
        (half, half, False),
        (nothing, nothing, False),
        (nothing, nothing, False),
        (half, half, True),
    ]


def test_paid_at_half_through_the_comporto_without_the_flag() -> None:
    """Without the flag the 50% runs to day 486."""
    half = Decimal("0.50")
    assert _rates(unpaid=False) == [
        (half, half, False),
        (half, half, False),
        (half, half, False),
        (half, half, True),
    ]


def test_the_flag_defaults_to_paid() -> None:
    """A CCNL that does not set the flag pays the days."""
    assert not SicknessCumulation.model_fields["therapy_unpaid"].default


def _treatment(
    episode: SicknessEpisode, earlier: tuple[SicknessEpisode, ...] = ()
) -> CumulativeTreatment:
    rules = load_ccnl("ceramica-sanitaria-stoviglieria-confindustria").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    return CumulativeTreatment(
        rules.sickness_rules, _cumulation(), episode, earlier, SicknessWorker()
    )


def _on(n: int) -> date:
    return _START + timedelta(days=n - 1)


def _therapy(first: int, last: int) -> tuple[date, ...]:
    return tuple(_on(n) for n in range(first, last + 1))


def test_a_chain_that_starts_anew_is_paid_anew() -> None:
    """200 sick days, 61 of work, then 150 days of therapy: 100% to day 91.

    The window holds 200 + n days, beyond 243 from the new day 44 without
    the therapy days; the new chain counts n.
    """
    earlier = SicknessEpisode("a", _on(1), _on(200))
    later = SicknessEpisode(
        "b", _on(262), _on(411), excluded_comporto_days=_therapy(262, 411)
    )
    treatment = _treatment(later, (earlier,))

    rates = [treatment.day(n, _on(261 + n)).rate for n in (44, 91, 92)]

    assert rates == [Decimal(1), Decimal(1), Decimal("0.66")]


def test_the_stays_of_the_chain_prolong_the_pay() -> None:
    """30 days in hospital and 400 of therapy: paid at 50% to day 273."""
    episode = SicknessEpisode(
        "a",
        _START,
        _on(700),
        hospital_stays=((_on(11), _on(40)),),
        excluded_comporto_days=_therapy(1, 400),
    )
    treatment = _treatment(episode)

    rates = [treatment.day(n, _on(n)).rate for n in (273, 274)]

    assert rates == [Decimal("0.50"), Decimal(0)]


def test_the_stated_therapy_days_are_left_out_without_a_serious_illness() -> None:
    """The caller states the days of the listed illnesses; no flag is checked."""
    episode = SicknessEpisode(
        "a", _START, _on(400), excluded_comporto_days=_therapy(1, 100)
    )
    treatment = _treatment(episode)

    days = [treatment.day(n, _on(n)) for n in (343, 344)]

    assert [d.beyond_comporto for d in days] == [False, True]
