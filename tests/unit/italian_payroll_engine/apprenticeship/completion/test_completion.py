"""Assofarm training ends after three years, subject to suspension extensions."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.completion.rules import (
    completed_contract,
    training_end,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _resolve_chain
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.errors import MissingRequiredFactError
from tests.unit.italian_payroll_engine.compensation.element.builders import (
    CHAIN_SENIORITY,
    CHAIN_WORKER,
)

_CCNL = load_ccnl("farmacie-municipalizzate-assofarm")
_LEVEL = _CCNL.level_by_code("4")
_START = date(2023, 1, 1)
_JANUARY = date(2026, 1, 1)


def _base(apprentice: Apprentice) -> Decimal:
    chain, _ = _resolve_chain(
        _CCNL,
        _LEVEL,
        apprentice,
        _JANUARY,
        worker=replace(CHAIN_WORKER, hired_on=_START),
        service=CHAIN_SENIORITY,
    )
    return chain.base


def test_communicated_completion_pays_qualified_level() -> None:
    """EUR 1,522.17 becomes EUR 1,652.61, a EUR 130.44 base increase."""
    assert _base(
        Apprentice(36, programme_months=36, training_ends_on=date(2025, 12, 31))
    ) == Decimal("1652.61")
    assert _base(
        Apprentice(37, programme_months=36, training_ends_on=date(2025, 12, 31))
    ) == Decimal("1652.61")


def test_suspension_threshold_and_extended_date() -> None:
    """30 days leave EUR 1,652.61; 31 extend to 31 January, EUR 1,522.17."""
    assert _base(Apprentice(36, programme_months=36, suspension_days=(30,))) == Decimal(
        "1652.61"
    )
    assert _base(Apprentice(37, programme_months=36, suspension_days=(31,))) == Decimal(
        "1522.17"
    )
    assert _base(
        Apprentice(37, programme_months=36, training_ends_on=date(2026, 1, 31))
    ) == Decimal("1522.17")
    assert isinstance(
        completed_contract(
            _CCNL,
            _LEVEL,
            Apprentice(37, suspension_days=(31,)),
            date(2026, 2, 1),
            _START,
        ),
        Permanent,
    )


@pytest.mark.parametrize(
    ("hire", "competence", "suspensions", "expected"),
    [
        (date(2023, 1, 16), _JANUARY, (), date(2026, 1, 15)),
        (date(2023, 1, 16), None, (), None),
        (None, _JANUARY, (), None),
        (date(2023, 1, 16), _JANUARY, None, None),
        (date(2023, 1, 16), _JANUARY, (31,), None),
        (date(2023, 1, 16), date(2026, 2, 1), (31,), date(2026, 2, 15)),
        (date(2023, 1, 16), date(2026, 2, 1), (), None),
    ],
)
def test_completion_dates_the_last_month_below_the_term(
    hire: date | None,
    competence: date | None,
    suspensions: tuple[int, ...] | None,
    expected: date | None,
) -> None:
    """The dated end counts in its month, but missing facts keep the stated count."""
    contract = Apprentice(35, suspension_days=suspensions)
    assert training_end(_CCNL, _LEVEL, contract, hire, competence) == expected


def test_other_tracks_keep_their_open_ended_progression() -> None:
    """An unrelated CCNL does not infer a 36-month conversion or base change."""
    other = load_ccnl("multiservizi-anip")
    apprentice = Apprentice(37, programme_months=36)
    assert (
        completed_contract(other, other.levels[0], apprentice, _JANUARY, _START)
        is apprentice
    )


def test_a_stated_end_closes_a_track_of_no_set_length() -> None:
    """CED sets no length: the stated end converts the apprentice."""
    ccnl = load_ccnl("ced-assoced")
    level = ccnl.level_by_code("4")
    track = "professionalizzante_36"
    stated = Apprentice(36, track=track, training_ends_on=date(2025, 12, 31))
    unstated = Apprentice(36, track=track)

    assert isinstance(
        completed_contract(ccnl, level, stated, _JANUARY, _START), Permanent
    )
    assert completed_contract(ccnl, level, unstated, _JANUARY, _START) is unstated


def test_stated_completion_with_only_a_qualified_pay_rule() -> None:
    """An undated or named training track still cannot be inferred."""
    ccnl = load_ccnl("tessile-pmi-uniontessile")
    level = ccnl.level_by_code("2")
    end = date(2025, 12, 31)
    stated = Apprentice(36, training_ends_on=end)
    assert training_end(ccnl, level, stated, _START) == end
    assert training_end(ccnl, level, Apprentice(36), _START) is None
    assert training_end(ccnl, level, replace(stated, track="unknown"), _START) is None
    no_cap = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"net_cap_after_training": False}
            ),
        }
    )
    assert training_end(no_cap, level, stated, _START) is None


def test_unknown_end_blocks_before_repeating_apprentice_pay() -> None:
    """The missing suspension history cannot silently produce EUR 1,522.17."""
    with pytest.raises(MissingRequiredFactError, match="training end"):
        _base(Apprentice(37, programme_months=36))
    assert _base(Apprentice(35, programme_months=36)) == Decimal("1522.17")


def test_without_the_start_the_completion_cannot_be_dated() -> None:
    """Past the training months with no hire day nor stated end: a fact missing."""
    with pytest.raises(MissingRequiredFactError, match="start date"):
        completed_contract(
            _CCNL,
            _LEVEL,
            Apprentice(37, programme_months=36, suspension_days=(30,)),
            _JANUARY,
            None,
        )


def test_a_suspension_extension_needs_the_training_months() -> None:
    """The extension counts from the training end, which must be stated."""
    track = next(
        t
        for t in _CCNL.apprenticeship
        if getattr(t, "suspension_extension_over_days", None) is not None
    )
    data = track.model_dump()
    data["training_months"] = None

    with pytest.raises(ValueError, match="requires training_months"):
        type(track).model_validate(data)


_STUDI = load_ccnl("studi-professionali-confprofessioni")


def _studi(apprentice: Apprentice, month: date, level: str = "4") -> object:
    return completed_contract(
        _STUDI, _STUDI.level_by_code(level), apprentice, month, _START
    )


@pytest.mark.parametrize(
    ("months", "suspensions", "month", "qualified"),
    [
        (35, None, date(2025, 12, 1), False),
        (36, (), _JANUARY, True),
        (36, (30,), _JANUARY, True),
        (36, (31,), _JANUARY, False),
        (37, (31,), date(2026, 2, 1), True),
    ],
)
def test_a_percentage_track_of_a_set_length_ends(
    months: int, suspensions: tuple[int, ...] | None, month: date, *, qualified: bool
) -> None:
    """Studi arts. 28 and 30: 93% to the end of the 36 months, then the level."""
    apprentice = Apprentice(months, suspension_days=suspensions)

    found = _studi(apprentice, month)

    assert isinstance(found, Permanent) is qualified
    assert qualified or found is apprentice


def test_the_end_of_a_percentage_track_may_be_stated_or_unknown() -> None:
    """The stated day wins; without it nor the suspensions the run stops."""
    stated = Apprentice(36, training_ends_on=date(2026, 1, 31))
    assert _studi(stated, _JANUARY) is stated
    assert isinstance(_studi(stated, date(2026, 2, 1)), Permanent)
    with pytest.raises(MissingRequiredFactError, match="training end"):
        _studi(Apprentice(36), _JANUARY)


def test_a_percentage_track_of_no_set_length_ignores_a_stated_end() -> None:
    """The university track of Studi lasts as the course: the share stays."""
    stated = Apprentice(
        36, track="alta_formazione_ricerca", training_ends_on=date(2025, 12, 31)
    )

    assert _studi(stated, _JANUARY, "2") is stated


def test_a_percentage_track_needs_the_months_of_its_extension() -> None:
    """The same check as the tracks of a lower level."""
    track = next(t for t in _STUDI.apprenticeship if t.training_months == 36)
    data = track.model_dump() | {"training_months": None}

    with pytest.raises(ValueError, match="requires training_months"):
        type(track).model_validate(data)


_BEAUTY = load_ccnl("acconciatura-estetica-confartigianato")


def _beauty(*suspensions: int) -> Decimal | None:
    apprentice = Apprentice(18, track="gruppo_2", suspension_days=suspensions)
    level = _BEAUTY.level_by_code("3")
    end = training_end(_BEAUTY, level, apprentice, date(2024, 9, 1))
    return None if end is None else Decimal((end - date(2026, 2, 28)).days)


@pytest.mark.parametrize(
    ("suspensions", "days"),
    [
        ((), 0),
        ((59,), 0),
        ((60,), 60),
        ((10, 50), 60),
        ((9, 51), 0),
        ((9, 61), 61),
    ],
)
def test_the_suspensions_reach_the_total(
    suspensions: tuple[int, ...], days: int
) -> None:
    """Acconciatura art. 25 point 6-bis: periods of ten days, sixty in all."""
    assert _beauty(*suspensions) == days


def test_the_total_needs_the_least_of_a_period() -> None:
    """A total with no measure of the periods is refused, and one of a day is not."""
    track = next(t for t in _BEAUTY.apprenticeship if t.name == "gruppo_2")
    data = track.model_dump() | {"suspension_extension_over_days": None}

    with pytest.raises(ValueError, match="needs suspension_extension_over_days"):
        type(track).model_validate(data)
    with pytest.raises(ValueError, match="greater than or equal to 1"):
        type(track).model_validate(
            track.model_dump() | {"suspension_extension_total_days": 0}
        )
    assert type(track).model_validate(
        track.model_dump() | {"suspension_extension_total_days": 1}
    )
