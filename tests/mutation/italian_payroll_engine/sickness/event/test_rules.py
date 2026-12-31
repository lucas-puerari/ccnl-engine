"""The rate of a day by the number of its event (Logistica cooperative art. 63 A)."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.event.models import EventPay, SicknessEvent
from italian_payroll_engine.sickness.event.rules import (
    event_rate,
    event_unsure,
    on_event_base,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_ONE = Decimal(1)


def _pay(**changes: object) -> EventPay:
    return EventPay.model_validate({
        "events": [
            {"rate": "1", "from_day": 1},
            {"rate": "0.90", "from_day": 2},
            {"rate": "0.80", "from_day": 3},
            {"rate": "0.70", "from_day": 4},
        ],
        "year_days": 180,
        "exempt_days": 240,
        **changes,
    })


def _rules(pay: EventPay | None) -> SicknessRules:
    return SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        max_duration_days=913,
        event_pay=pay,
    )


def _ill(
    name: str,
    first: date,
    days: int = 5,
    *,
    exempt: bool | None = False,
    **facts: object,
) -> SicknessEpisode:
    return SicknessEpisode(
        name,
        first,
        first + timedelta(days=days - 1),
        short_absence_exempt=exempt,
        **facts,  # type: ignore[arg-type]
    )


_F, _M, _A = (_ill(f"S{n}", date(2026, n, 9)) for n in (2, 3, 4))


def _treatment(
    episode: SicknessEpisode, *earlier: SicknessEpisode, pay: EventPay | None = None
) -> YearTreatment:
    return YearTreatment(
        _rules(pay or _pay()), episode, earlier, SicknessWorker(), lambda _: _ONE
    )


def _rates(treatment: YearTreatment, *indexes: int) -> list[str]:
    first = treatment.episode.started_on
    found = [event_rate(treatment, n, first + timedelta(days=n - 1)) for n in indexes]
    return [str(r) for r in found]


_NOW = date(2026, 10, 5)


@pytest.mark.parametrize(
    ("earlier", "rates"),
    [
        ((), ["1", "1", "1", "1"]),
        ((_F,), ["0", "0.90", "0.90", "0.90"]),
        ((_F, _M), ["0", "0", "0.80", "0.80"]),
        ((_F, _M, _A), ["0", "0", "0", "0.70"]),
        ((_F, _M, _A, _ill("S5", date(2026, 5, 9))), ["0", "0", "0", "0.70"]),
    ],
    ids=["first", "second", "third", "fourth", "fifth"],
)
def test_the_rate_follows_the_event(
    earlier: tuple[SicknessEpisode, ...], rates: list[str]
) -> None:
    """The days 1 to 4 of each."""
    assert _rates(_treatment(_ill("S10", _NOW), *earlier), 1, 2, 3, 4) == rates


def test_certified_events_override_existing_pay_bands() -> None:
    """The full rate replaces both ordinary targets only for certified events."""
    rules = _rules(None).model_copy(update={"full_pay_certified_events": True})
    stay = _ill("hospital", _NOW, hospital_stays=((_NOW, _NOW),))
    plain = _ill("ordinary", _NOW)
    protected = YearTreatment(rules, stay, (), SicknessWorker(), lambda _: Decimal(0))
    ordinary = YearTreatment(rules, plain, (), SicknessWorker(), lambda _: Decimal(0))
    assert event_rate(protected, 1, _NOW) == _ONE
    assert event_rate(protected, 5, _NOW + timedelta(days=4)) == _ONE
    assert event_rate(ordinary, 1, _NOW) is None


def test_the_day_of_the_run_has_the_rate_in_and_after_the_waiting_days() -> None:
    """The same rate reaches both figures of the day."""
    day = _treatment(_ill("S10", _NOW), _F).day(2, date(2026, 10, 6))

    assert (day.rate, day.carenza_rate) == (Decimal("0.90"), Decimal("0.90"))
    assert not day.beyond_comporto


def test_the_count_starts_on_the_first_of_january() -> None:
    """An event of 31 December is of the other year, one of 1 January counts."""
    ill = _ill("S10", _NOW)

    assert _rates(_treatment(ill, _ill("S0", date(2025, 12, 31), 1)), 1) == ["1"]
    assert _rates(_treatment(ill, _ill("S0", date(2026, 1, 1), 1)), 1) == ["0"]


def test_a_relapse_keeps_the_number_of_its_event() -> None:
    """It is no event of its own, for itself or for the later ones."""
    relapse = _ill("S3", date(2026, 3, 9), relapse_of="S2")

    assert _rates(_treatment(relapse, _F), 6) == ["1"]
    assert _rates(_treatment(_ill("S10", _NOW), _F, relapse), 2) == ["0.90"]


@pytest.mark.parametrize(
    "facts",
    [
        {"serious_illness": True},
        {"hospital_stays": ((date(2026, 2, 9), date(2026, 2, 9)),)},
        {"exempt": True},
    ],
    ids=["serious", "hospital", "stated"],
)
def test_an_exempt_case_is_whole_and_no_event(facts: dict[str, object]) -> None:
    """In full for 240 days; the next illness is the first event."""
    case = _ill("S2", date(2026, 2, 9), **facts)  # type: ignore[arg-type]

    assert _rates(_treatment(case, _ill("S1", date(2026, 1, 9))), 1, 240, 241) == [
        "1",
        "1",
        "0",
    ]
    assert _rates(_treatment(_ill("S10", _NOW), case), 1) == ["1"]


def test_the_year_pays_one_hundred_and_eighty_days() -> None:
    """170 days before: the tenth day is the 180th, an exempt case is not in."""
    long = _ill("S2", date(2026, 2, 1), 170)
    exempt = _ill("S0", date(2026, 1, 1), 31, exempt=True)
    treatment = _treatment(_ill("S10", _NOW, 20), exempt, long)

    assert _rates(treatment, 10, 11) == ["0.90", "0"]


def test_an_illness_over_the_new_year_starts_the_days_again() -> None:
    """The 180 days are of the calendar year of the day."""
    treatment = _treatment(_ill("S1", date(2025, 6, 1), 300))

    assert _rates(treatment, 180, 181, 214, 215) == ["1", "0", "0", "1"]


def test_a_ccnl_without_events_sets_no_rate() -> None:
    """The other rules hold."""
    treatment = _treatment(_ill("S10", _NOW))
    plain = YearTreatment(
        _rules(None), treatment.episode, (), SicknessWorker(), lambda _: _ONE
    )

    assert event_rate(plain, 1, _NOW) is None
    assert not plain.exemption_reach


@pytest.mark.parametrize(
    ("own", "before", "unsure"),
    [
        (False, (), False),
        (False, (_F,), False),
        (None, (), False),
        (None, (_F,), True),
        (True, (_ill("S2", date(2026, 2, 9), exempt=None),), False),
        (False, (_ill("S2", date(2026, 2, 9), exempt=None),), True),
        (False, (_F, _M, _A, _ill("S5", date(2026, 5, 9), exempt=None)), False),
    ],
    ids=["first", "second", "whole", "own", "exempt", "earlier", "last-rate"],
)
def test_an_unstated_exemption_is_reported_when_it_counts(
    own: bool | None, before: tuple[SicknessEpisode, ...], unsure: bool
) -> None:
    """The number that pays more is taken meanwhile."""
    treatment = _treatment(_ill("S10", _NOW, exempt=own), *before)

    assert event_unsure(treatment, _pay()) is unsure
    assert treatment.exemption_reach is unsure


def test_an_unstated_earlier_case_takes_the_higher_rate() -> None:
    """As if it had been exempt."""
    earlier = _ill("S2", date(2026, 2, 9), exempt=None)

    assert _rates(_treatment(_ill("S10", _NOW), earlier), 1) == ["1"]


def _chain() -> MonthlyPayChain:
    epa = Allowance.model_validate({
        "code": "EPA",
        "description": "epa",
        "monthly": {
            "periods": [
                {"valid_from": "2020-01-01", "valid_until": None, "value": "250.00"}
            ]
        },
    })
    return MonthlyPayChain(
        base=Decimal(750), seniority=Decimal(0), allowances=((epa, Decimal(250)),)
    )


def test_the_rates_are_of_the_normal_pay() -> None:
    """750 of 1000 a month: 75%, and 67.5% for the second event."""
    lowered = on_event_base(_rules(_pay(normal_pay=True)), _chain())

    assert lowered is not None
    assert isinstance(lowered.event_pay, EventPay)
    assert lowered.event_pay.events[1] == SicknessEvent.model_construct(
        rate=Decimal("0.6750"), from_day=2
    )
    assert lowered.event_pay.exempt_rate == Decimal("0.75")


def test_the_rates_stay_on_the_whole_pay() -> None:
    """Without the flag, a chain or an event rule."""
    whole, normal, none = _rules(_pay()), _rules(_pay(normal_pay=True)), _rules(None)

    assert on_event_base(whole, _chain()) is whole
    assert on_event_base(normal, None) is normal
    assert on_event_base(none, _chain()) is none
    assert on_event_base(None, _chain()) is None


@pytest.mark.parametrize(
    "later",
    [{"rate": "0.95", "from_day": 2}, {"rate": "0.90", "from_day": 1}],
    ids=["rate", "day"],
)
def test_a_later_event_never_pays_more(later: dict[str, object]) -> None:
    """The unsure number is read on that order."""
    first = {"rate": "0.90", "from_day": 2}

    with pytest.raises(ValidationError, match="never pays more"):
        _pay(events=[first, later])
    assert len(_pay(events=[first, first]).events) == 2


def test_the_event_rule_counts_the_year() -> None:
    """The history before 1 January is not needed, that after it is."""
    assert _rules(_pay()).counts_the_year
    assert not _rules(None).counts_the_year
