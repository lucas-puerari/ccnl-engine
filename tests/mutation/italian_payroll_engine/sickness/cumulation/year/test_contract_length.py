"""The carenza by event of a contract within ``short_term_months``."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.contract_length.rules import (
    contract_length_issues,
    for_contract,
)
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.integration.condition.models import CarenzaByEvent
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_ONE, _HALF = Decimal(1), Decimal("0.50")
_EVENTS = CarenzaByEvent(
    from_event=3,
    rates=(Decimal("0.66"), _HALF),
    day_rates=(Decimal(0), Decimal(0), _HALF),
    short_term_months=4,
)
_RULES = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    carenza_by_event=_EVENTS,
)
_FIXED = SicknessWorker(fixed_term=True)


@pytest.mark.parametrize(
    ("fixed_term", "months", "third"),
    [
        pytest.param(True, 4, ["0", "0", "0.50"], id="four-months"),
        pytest.param(True, 1, ["0", "0", "0.50"], id="one-month"),
        pytest.param(True, 5, ["0.66"] * 3, id="five-months"),
        pytest.param(True, None, ["0.66"] * 3, id="unstated"),
        pytest.param(False, 4, ["0.66"] * 3, id="not-a-fixed-term"),
    ],
)
def test_the_rates_of_the_third_event(
    fixed_term: bool, months: int | None, third: list[str]
) -> None:
    """Only a fixed term within the limit goes straight to the day rates."""
    worker = SicknessWorker(fixed_term=fixed_term, contract_months=months)
    own = for_contract(_RULES, worker).carenza_by_event

    assert own is not None
    assert [own.rate_of(3, day) for day in (1, 2, 3)] == [Decimal(r) for r in third]
    assert own.rate_of(2, 1) == _ONE


def test_the_rules_without_the_clause_are_kept() -> None:
    """No carenza by event, or no limit: every contract alike."""
    short = SicknessWorker(fixed_term=True, contract_months=1)
    bare = _RULES.model_copy(update={"carenza_by_event": None})
    unlimited = _EVENTS.model_copy(update={"short_term_months": None})
    alike = _RULES.model_copy(update={"carenza_by_event": unlimited})

    assert for_contract(bare, short) is bare
    assert for_contract(alike, short).carenza_by_event is unlimited


def test_the_limit_needs_the_rates_it_goes_to() -> None:
    """``short_term_months`` without ``day_rates`` is refused."""
    with pytest.raises(ValidationError, match="short_term_months needs day_rates"):
        CarenzaByEvent(from_event=3, rates=(_HALF,), short_term_months=4)


def _episode(rank: int, *, exempt: bool | None = False) -> SicknessEpisode:
    start = date(2026, rank, 5)
    return SicknessEpisode(
        f"e{rank}", start, start.replace(day=7), short_absence_exempt=exempt
    )


def _year(
    rank: int,
    worker: SicknessWorker = _FIXED,
    rules: SicknessRules = _RULES,
    *,
    exempt: bool | None = False,
) -> YearTreatment:
    earlier = tuple(_episode(n) for n in range(1, rank))
    episode = _episode(rank, exempt=exempt)
    return YearTreatment(rules, episode, earlier, worker, lambda _: _ONE)


def test_an_unstated_length_is_asked() -> None:
    """The third event of a fixed term of unknown length."""
    (issue,) = contract_length_issues(_year(3))

    assert issue.code == "sickness_contract_length_unknown"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.FACT
    assert issue.fact == "planned_months"
    assert issue.capability == "sickness"
    assert issue.message == (
        "sickness episode 'e3': the CCNL pays the first days less to a contract "
        "of up to 4 months; state its planned length (FixedTerm.planned_months), "
        "the rates of a longer contract are paid meanwhile"
    )


def test_an_event_that_may_be_exempt_is_asked_too() -> None:
    """The exemption is not stated: the event may be paid less."""
    assert len(contract_length_issues(_year(3, exempt=None))) == 1


def test_an_exemption_that_does_not_count_is_ignored() -> None:
    """A CCNL that counts every event reads no exemption."""
    every = _EVENTS.model_copy(update={"exemptions": False})
    rules = _RULES.model_copy(update={"carenza_by_event": every})

    assert len(contract_length_issues(_year(3, rules=rules, exempt=True))) == 1


@pytest.mark.parametrize(
    "year",
    [
        pytest.param(_year(2), id="second-event"),
        pytest.param(_year(3, exempt=True), id="exempt"),
        pytest.param(_year(3, SicknessWorker()), id="permanent"),
        pytest.param(
            _year(3, SicknessWorker(fixed_term=True, contract_months=5)), id="stated"
        ),
        pytest.param(
            _year(3, rules=_RULES.model_copy(update={"carenza_by_event": None})),
            id="no-events",
        ),
        pytest.param(
            _year(
                3,
                rules=_RULES.model_copy(
                    update={
                        "carenza_by_event": _EVENTS.model_copy(
                            update={"short_term_months": None}
                        )
                    }
                ),
            ),
            id="no-limit",
        ),
        pytest.param(_year(5), id="the-same-rates"),
    ],
)
def test_nothing_is_asked_when_the_length_changes_nothing(year: YearTreatment) -> None:
    """The rates are the same, or the length is known."""
    assert contract_length_issues(year) == ()
