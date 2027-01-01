"""Boundaries of episode-specific disability and dated serious-day rates."""

from datetime import date, timedelta
from decimal import Decimal
from typing import cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.comporto.disability.models import (
    DisabilityBand,
    DisabilityExtension,
)
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import _dated_rules

_START = date(2026, 4, 5)


def _year(qualified: bool | None, *, changed: bool = True) -> YearTreatment:
    """Return a year treatment with or without the optional extension.

    Returns:
        The treatment under in-memory dated sickness rules.
    """
    work = load_ccnl("studi-professionali-confprofessioni").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    rules = _dated_rules(work.sickness_rules, date(2026, 12, 31))
    assert rules is not None
    if not changed:
        rules = rules.model_copy(update={"disability_extension": None})
    episode = SicknessEpisode(
        "D",
        _START,
        _START + timedelta(days=360),
        serious_illness=True,
        intensive_support_disability_illness=qualified,
    )
    return YearTreatment(rules, episode, (), SicknessWorker(), lambda _: Decimal(1))


@pytest.mark.parametrize(
    ("number", "rate", "beyond"),
    [
        (270, "1", False),
        (271, "1", False),
        (300, "1", False),
        (301, "0", False),
        (360, "0", False),
        (361, "1", True),
    ],
)
def test_distinct_protected_and_paid_edges(
    number: int, rate: str, beyond: bool
) -> None:
    """At EUR 10/day, days 300/301 pay EUR 10/0; 360 kept, 361 not."""
    got = _year(True).day(number, _START + timedelta(days=number - 1))
    assert got.beyond_comporto is beyond
    assert got.rate == Decimal(rate)


@pytest.mark.parametrize("fact", [False, None])
def test_a_status_without_attribution_does_not_extend(fact: bool | None) -> None:
    """Neither a negative nor unstated episode fact extends day 271."""
    got = _year(fact).day(271, _START + timedelta(days=270))
    assert got.beyond_comporto


@pytest.mark.parametrize("bad", [1, "yes"])
def test_certification_flag_must_be_boolean(bad: object) -> None:
    """Neither a number nor text is documentary certification."""
    with pytest.raises(InvalidInputError, match="intensive_support_disability_illness"):
        SicknessEpisode(
            "bad",
            _START,
            _START,
            intensive_support_disability_illness=cast("bool", bad),
        )


def test_the_optional_extension_defaults_to_no_change() -> None:
    """Without the optional rule, even a certified episode ends at 270."""
    got = _year(True, changed=False).day(271, _START + timedelta(days=270))
    assert got.beyond_comporto


@pytest.mark.parametrize(("paid", "protected"), [(None, 360), (300, None), (361, 360)])
def test_paid_limit_cannot_exceed_or_outlive_protection(
    paid: int | None, protected: int | None
) -> None:
    """A half-stated pair or day 361 paid past day 360 is invalid."""
    with pytest.raises(ValidationError, match="paid days must not exceed protected"):
        DisabilityExtension(
            valid_from=date(2026, 12, 4),
            bands=(DisabilityBand(seniority_months_from=0, extra_days=90),),
            rate=Decimal(1),
            paid_days=paid,
            protected_days=protected,
        )


def test_a_plain_extension_keeps_the_old_optional_defaults() -> None:
    """The older relative extension has no new absolute caps."""
    rule = DisabilityExtension(
        valid_from=date(2026, 12, 4),
        bands=(DisabilityBand(seniority_months_from=0, extra_days=90),),
        rate=Decimal(1),
    )
    assert rule.protected_days is None
    assert rule.paid_days is None


def test_one_illness_alone_counts_its_own_days() -> None:
    """Without a window the days of the illness meet the same limits."""
    year = _year(True)
    year.__dict__["window"] = None
    first = int(year.limit) + 1
    for number, rate, beyond in ((first, "1", False), (301, "0", False)):
        got = year.day(number, _START + timedelta(days=number - 1))
        assert (got.rate, got.beyond_comporto) == (Decimal(rate), beyond)
        assert got.employer_unpaid is (rate == "0")
    assert year.day(361, _START + timedelta(days=360)).beyond_comporto
