"""Hand oracles: the Chimica sickness, art. 40 B-C and art. 31 of 2025.

Seniority band up to three years: 90 days in full, 150 at half, comporto
240 days.  Contracts of a planned length up to 9 months, 1, 2 and 3 years
and apprenticeships: 30/60, 45/90, 60/120, 75/150.  A certified disability
extends the comporto by 30%, rounded up (240 -> 312, 60 -> 78), not the
pay.  The therapy days are left out up to 100% of the comporto; the stays
over 7 days up to 40 days of each continuous event; an exhausted treatment
starts anew with a stay of more than 10 days.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.sickness.cumulation.events.rules import continuous_events
from italian_payroll_engine.sickness.cumulation.extended.rules import disability_unknown
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_START = date(2026, 1, 1)
_PERMANENT = SicknessWorker()


def _rules() -> tuple[SicknessRules, SicknessCumulation]:
    agreement = load_ccnl("chimica-farmaceutica-federchimica")
    assert agreement.work_rules is not None
    rules = agreement.work_rules.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    return rules, rules.cumulation


def _day(n: int) -> date:
    """Return day ``n`` of the sickness from 1 January 2026, the first being 1.

    Returns:
        The date.
    """
    return _START + timedelta(days=n - 1)


def _treatment(
    episode: SicknessEpisode,
    worker: SicknessWorker = _PERMANENT,
    earlier: tuple[SicknessEpisode, ...] = (),
    cumulation: SicknessCumulation | None = None,
) -> CumulativeTreatment:
    rules, own = _rules()
    return CumulativeTreatment(rules, cumulation or own, episode, earlier, worker)


def _long(days: int, **facts: object) -> SicknessEpisode:
    """Return one episode of ``days`` days from 1 January 2026.

    Returns:
        The episode, with ``facts``.
    """
    return SicknessEpisode("e", _START, _day(days), **facts)  # type: ignore[arg-type]


def _fixed(months: int | None) -> SicknessWorker:
    return SicknessWorker(fixed_term=True, contract_months=months)


@pytest.mark.parametrize(
    ("worker", "full", "comporto"),
    [
        (_PERMANENT, 90, 240),
        (_fixed(9), 30, 60),
        (_fixed(10), 45, 90),
        (_fixed(12), 45, 90),
        (_fixed(13), 60, 120),
        (_fixed(24), 60, 120),
        (_fixed(36), 75, 150),
        (_fixed(37), 90, 240),
        (SicknessWorker(apprentice=True, contract_months=36), 75, 150),
        (SicknessWorker(contract_months=9), 90, 240),
    ],
    ids=["permanent", "9", "10", "12", "13", "24", "36", "37", "apprentice", "stated"],
)
def test_the_band_of_the_contract(
    worker: SicknessWorker, full: int, comporto: int
) -> None:
    """The planned length picks the shortest band holding it."""
    treatment = _treatment(_long(10), worker)
    assert (treatment.full_pay_limit(), treatment.comporto_limit()) == (
        full,
        comporto,
    )


def test_an_unstated_length_is_a_missing_fact() -> None:
    """A fixed-term contract of unknown length cannot pick its band."""
    with pytest.raises(MissingRequiredFactError, match="planned_months"):
        _ = _treatment(_long(10), _fixed(None)).band


@pytest.mark.parametrize(
    ("n", "rate", "beyond"),
    [(30, "1", False), (31, "0.5", False), (60, "0.5", False), (61, "0", True)],
)
def test_a_nine_month_contract(n: int, rate: str, beyond: bool) -> None:
    """30 days in full, 30 at half, then past the comporto and unpaid."""
    result = _treatment(_long(70), _fixed(9)).day(n, _day(n))
    assert (result.rate, result.beyond_comporto) == (Decimal(rate), beyond)


@pytest.mark.parametrize(
    ("n", "rate", "beyond"),
    [(240, "0.5", False), (241, "0", False), (312, "0", False), (313, "0", True)],
)
def test_a_disability_extends_the_comporto_not_the_pay(
    n: int, rate: str, beyond: bool
) -> None:
    """Comporto ceil(240 x 1.3) = 312; the half pay still ends on day 240."""
    worker = SicknessWorker(disabled=True)
    result = _treatment(_long(330), worker).day(n, _day(n))
    assert (result.rate, result.beyond_comporto) == (Decimal(rate), beyond)
    assert _treatment(_long(10), worker).comporto_limit() == 312


def test_the_disability_of_a_short_contract() -> None:
    """Nine months: ceil(60 x 1.3) = 78; not disabled, 60."""
    disabled = SicknessWorker(fixed_term=True, contract_months=9, disabled=True)
    assert _treatment(_long(10), disabled).comporto_limit() == 78
    assert _treatment(_long(10), _fixed(9)).comporto_limit() == 60


@pytest.mark.parametrize(
    ("disabled", "n", "unknown"),
    [
        (None, 200, False),
        (None, 241, True),
        (None, 312, True),
        (None, 313, False),
        (False, 241, False),
        (True, 241, False),
    ],
)
def test_an_unstated_disability_is_reported(
    disabled: bool | None, n: int, unknown: bool
) -> None:
    """Days 241-312 would be kept by a disability the roles do not state."""
    treatment = _treatment(_long(330), SicknessWorker(disabled=disabled))
    assert disability_unknown(treatment, _day(n)) is unknown


def test_no_increase_without_the_rule() -> None:
    """A cumulation without the increase keeps 240 for a disabled worker."""
    _, cumulation = _rules()
    plain = cumulation.model_copy(update={"disabled_comporto_increase": None})
    treatment = _treatment(_long(10), SicknessWorker(disabled=True), cumulation=plain)
    assert treatment.comporto_limit() == 240
    unknown = _treatment(_long(330), SicknessWorker(), cumulation=plain)
    assert not disability_unknown(unknown, _day(241))


_THERAPY = tuple(_day(n) for n in range(1, 71))


@pytest.mark.parametrize(
    ("worker", "cap", "count"),
    [
        (_fixed(9), "1", 40),  # 100 - min(70, 60)
        (_fixed(9), None, 30),  # 100 - 70, without the cap
        (SicknessWorker(fixed_term=True, contract_months=9, disabled=True), "1", 30),
    ],
    ids=["capped", "uncapped", "disabled"],
)
def test_the_therapy_days_up_to_the_comporto(
    worker: SicknessWorker, cap: str | None, count: int
) -> None:
    """70 therapy days in 100: at most 60 out (78 for a disabled worker)."""
    _, cumulation = _rules()
    share = None if cap is None else Decimal(cap)
    capped = cumulation.model_copy(update={"therapy_cap_share": share})
    episode = _long(100, excluded_comporto_days=_THERAPY)
    treatment = _treatment(episode, worker, cumulation=capped)
    assert treatment.comporto_count(_day(100)) == count


def _stay(first: int, days: int) -> tuple[date, date]:
    return (_day(first), _day(first + days - 1))


def test_the_stays_are_left_out_per_event() -> None:
    """Two events of 50 days with a stay of 30: 30 out of each, 40 counted.

    Over the window the 40-day maximum would leave 60 counted.
    """
    first = SicknessEpisode("a", _day(1), _day(50), hospital_stays=(_stay(1, 30),))
    second = SicknessEpisode("b", _day(61), _day(110), hospital_stays=(_stay(61, 30),))
    treatment = _treatment(second, earlier=(first,))
    assert treatment.comporto_count(_day(110)) == 40
    _, cumulation = _rules()
    rule = cumulation.hospital_comporto
    assert rule is not None
    window = cumulation.model_copy(
        update={"hospital_comporto": rule.model_copy(update={"per_event": False})}
    )
    assert (
        _treatment(second, earlier=(first,), cumulation=window).comporto_count(
            _day(110)
        )
        == 60
    )


def test_one_event_keeps_its_forty_days() -> None:
    """Adjacent episodes are one event: 30 + 30 days of stays, 40 out.

    A stay of 7 days is not over 7: it counts.
    """
    first = SicknessEpisode("a", _day(1), _day(50), hospital_stays=(_stay(1, 30),))
    second = SicknessEpisode(
        "b",
        _day(51),
        _day(110),
        hospital_stays=(_stay(51, 30), _stay(90, 7)),
    )
    assert _treatment(second, earlier=(first,)).comporto_count(_day(110)) == 70
    assert [len(e) for e in continuous_events((second, first))] == [2]


def test_the_events_are_split_by_a_day_of_work() -> None:
    """A day of work between two episodes makes two events."""
    first = SicknessEpisode("a", _day(1), _day(10))
    second = SicknessEpisode("b", _day(12), _day(20))
    joined = SicknessEpisode("c", _day(11), _day(20))
    assert [len(e) for e in continuous_events((first, second))] == [1, 1]
    assert [len(e) for e in continuous_events((first, joined))] == [2]


@pytest.mark.parametrize(
    ("length", "n", "rate"),
    [(12, 259, "0"), (12, 260, "1"), (12, 271, "1"), (10, 260, "0")],
    ids=["before", "restarted", "stay", "ten-days"],
)
def test_a_long_stay_restarts_an_exhausted_treatment(
    length: int, n: int, rate: str
) -> None:
    """Disabled, the job is kept to day 312; the pay ran out on day 240.

    A stay from day 260 of 12 days (over 10) starts the pay anew in full
    from its first day; one of 10 days does not.  The stay is left out of
    the comporto, which goes on.
    """
    episode = _long(300, hospital_stays=(_stay(260, length),))
    treatment = _treatment(episode, SicknessWorker(disabled=True))
    result = treatment.day(n, _day(n))
    assert result.rate == Decimal(rate)
    assert not result.beyond_comporto


def test_a_stay_from_the_first_day_restarts_nothing() -> None:
    """A stay that opens the episode follows no exhausted pay."""
    episode = _long(30, hospital_stays=(_stay(1, 12),))
    assert _treatment(episode).paid_rate(_day(5)) == Decimal(1)


def test_without_the_rule_no_restart() -> None:
    """The cumulation without the restart keeps the day unpaid."""
    _, cumulation = _rules()
    plain = cumulation.model_copy(update={"exhausted_restart_stay_days": None})
    episode = _long(300, hospital_stays=(_stay(260, 12),))
    treatment = _treatment(episode, SicknessWorker(disabled=True), cumulation=plain)
    assert treatment.paid_rate(_day(260)) == 0


def test_the_term_bands_increase() -> None:
    """Bands out of order or repeated are refused."""
    _, cumulation = _rules()
    dumped = cumulation.model_dump()
    dumped["term_bands"] = list(reversed(dumped["term_bands"]))
    with pytest.raises(ValidationError, match="term bands must increase"):
        SicknessCumulation.model_validate(dumped)
    dumped["term_bands"] = [dumped["term_bands"][0]] * 2
    with pytest.raises(ValidationError, match="term bands must increase"):
        SicknessCumulation.model_validate(dumped)
