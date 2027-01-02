"""Months of a seniority freeze left out of the increments (ABI art. 103 c. 3)."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.freeze.models import SeniorityFreeze
from italian_payroll_engine.seniority.freeze.rules import (
    freezes_at,
    freezes_of_hire,
    frozen_training,
    months_without_freeze,
)
from italian_payroll_engine.seniority.models import SeniorityIncrements

_ABI = SeniorityFreeze(valid_from=date(2013, 1, 1), valid_until=date(2014, 8, 1))


@pytest.mark.parametrize(
    ("counted_on", "competence", "expected"),
    [
        (date(2012, 1, 1), date(2026, 1, 1), 100 - 19),
        (date(2013, 7, 1), date(2026, 1, 1), 100 - 13),
        (date(2015, 1, 1), date(2026, 1, 1), 100),
        (date(2012, 1, 1), date(2013, 6, 15), 100 - 5),
    ],
    ids=["whole_freeze", "half_freeze", "after_freeze", "inside_the_freeze"],
)
def test_aged_months_lose_their_overlap(
    counted_on: date, competence: date, expected: int
) -> None:
    """19 months frozen; only the months aged since the stated date count."""
    assert months_without_freeze(100, (_ABI,), counted_on, competence) == expected


def test_never_below_zero() -> None:
    """A few stated months cannot go negative."""
    assert months_without_freeze(3, (_ABI,), date(2012, 1, 1), date(2026, 1, 1)) == 0


def test_a_freeze_ends_after_it_starts() -> None:
    """The end is the first day after the period."""
    with pytest.raises(ValidationError, match="ends after it starts"):
        SeniorityFreeze(valid_from=date(2014, 8, 1), valid_until=date(2013, 1, 1))


def test_bancari_abi_declares_the_2013_2014_freeze() -> None:
    """Art. 103 c. 3: 1 January 2013 - 31 July 2014."""
    increments = load_ccnl("bancari-abi").parameters.seniority_increments

    assert increments.freezes == (_ABI,)


@pytest.mark.parametrize(
    ("hired_on", "training_end"),
    [
        (date(2023, 3, 1), None),
        (date(2023, 3, 1), date(2026, 2, 28)),
        (date(2023, 1, 2), date(2026, 1, 1)),
        (date(2025, 12, 31), None),
    ],
    ids=["in-training", "ended-after", "last-day", "eve"],
)
def test_the_training_before_the_clause_is_frozen(
    hired_on: date, training_end: date | None
) -> None:
    """Pulizia art. 58 point 7 bis, "già in forza al 1° gennaio 2026"."""
    rules = load_ccnl(
        "pulizia-artigianato-confartigianato"
    ).parameters.seniority_increments

    (freeze,) = frozen_training(rules, hired_on, training_end).freezes

    assert (freeze.valid_from, freeze.valid_until) == (hired_on, date(2026, 1, 1))


@pytest.mark.parametrize(
    ("hired_on", "training_end"),
    [(None, None), (date(2026, 1, 1), None), (date(2023, 1, 1), date(2025, 12, 31))],
    ids=["no-hire", "later-hire", "qualified-before"],
)
def test_the_others_keep_the_rules(
    hired_on: date | None, training_end: date | None
) -> None:
    """The clause names the apprentices in service on 1 January 2026 alone."""
    rules = load_ccnl(
        "pulizia-artigianato-confartigianato"
    ).parameters.seniority_increments

    assert frozen_training(rules, hired_on, training_end) is rules


@pytest.mark.parametrize(
    ("hired_on", "training_end", "counted_from"),
    [
        (date(2020, 1, 1), date(2024, 12, 31), date(2025, 1, 1)),
        (date(2020, 1, 2), date(2025, 1, 1), date(2025, 1, 1)),
        (date(2019, 12, 1), date(2024, 11, 30), date(2024, 12, 1)),
        (date(2023, 3, 1), None, date(2025, 1, 1)),
    ],
    ids=["ended-on-the-eve", "open-on-the-day", "ended-before", "in-training"],
)
def test_a_former_training_is_left_out_too(
    hired_on: date, training_end: date | None, counted_from: date
) -> None:
    """Comunicazione art. 36: no month of training before 2025 counts."""
    rules = load_ccnl(
        "comunicazione-artigianato-confartigianato"
    ).parameters.seniority_increments

    (freeze,) = frozen_training(rules, hired_on, training_end).freezes

    assert (freeze.valid_from, freeze.valid_until) == (hired_on, counted_from)


def test_a_training_started_in_2025_counts() -> None:
    """Hired on 1 January 2025: from the hire, also once kept on."""
    rules = load_ccnl(
        "comunicazione-artigianato-confartigianato"
    ).parameters.seniority_increments

    assert frozen_training(rules, date(2025, 1, 1), None) is rules
    assert frozen_training(rules, date(2025, 1, 1), date(2025, 12, 31)) is rules


def test_the_former_training_needs_its_day() -> None:
    """The field is of a clause that names the day the apprentices count from."""
    rules = load_ccnl("bancari-abi").parameters.seniority_increments
    fields = rules.model_dump() | {"former_training_excluded": True}

    with pytest.raises(ValidationError, match="needs apprentice_counted_from"):
        SeniorityIncrements.model_validate(fields)


def test_a_ccnl_without_the_clause_keeps_its_freezes() -> None:
    """Bancari ABI counts its apprentices from the hire."""
    rules = load_ccnl("bancari-abi").parameters.seniority_increments

    assert frozen_training(rules, date(2020, 1, 1), None) is rules


@pytest.mark.parametrize(
    ("counted_on", "months", "counted"),
    [
        (date(2010, 1, 1), 192, 156),
        (date(2012, 12, 1), 157, 156),
        (date(2013, 1, 1), 156, 156),
        (date(2014, 1, 1), 144, 144),
    ],
    ids=["years-before", "month-before", "on-the-day", "after"],
)
def test_the_service_before_the_first_day_of_the_level(
    counted_on: date, months: int, counted: int
) -> None:
    """Portieri art. 129 j): a D4 counts from 1 January 2013, to January 2026."""
    rules = load_ccnl(
        "portieri-fabbricati-confedilizia"
    ).parameters.seniority_increments
    freezes = freezes_at(rules, "D4")

    assert months_without_freeze(months, freezes, counted_on, date(2026, 1, 1)) == (
        counted
    )


def test_the_first_day_of_the_level_adds_to_the_freezes() -> None:
    """The freezes of the CCNL stay; a level without a day has those alone."""
    abi = load_ccnl("bancari-abi").parameters.seniority_increments
    rules = abi.model_copy(update={"counted_from_by_level": {"X": date(2013, 1, 1)}})

    first, own = freezes_at(rules, "X")

    assert first == _ABI
    assert (own.valid_from, own.valid_until) == (date.min, date(2013, 1, 1))
    assert freezes_at(rules, "Y") == (_ABI,)


_UNEBA = SeniorityFreeze(
    valid_from=date(2020, 6, 1),
    valid_until=date(2023, 1, 1),
    hired_until=date(2020, 2, 14),
)


@pytest.mark.parametrize(
    ("hired_on", "months", "expected"),
    [
        (date(2020, 2, 14), 1, (_ABI, _UNEBA)),
        (date(2020, 2, 15), 200, (_ABI,)),
        (None, 72, (_ABI, _UNEBA)),
        (None, 71, (_ABI,)),
        (None, 70, (_ABI,)),
    ],
    ids=["last-day", "day-after", "served-since", "a-month-less", "later-service"],
)
def test_a_freeze_of_the_staff_hired_by_a_day(
    hired_on: date | None, months: int, expected: tuple[SeniorityFreeze, ...]
) -> None:
    """UNEBA art. 48; without a hire date the service of March 2026 decides."""
    found = freezes_of_hire((_ABI, _UNEBA), months, date(2026, 3, 1), hired_on)

    assert found == expected


@pytest.mark.parametrize(
    ("months", "counted"), [(1, ()), (2, (_UNEBA,))], ids=["short", "reaching"]
)
def test_two_months_after_the_last_day_of_hire_the_service_decides(
    months: int, counted: tuple[SeniorityFreeze, ...]
) -> None:
    """Without a hire date, April 2020 needs two months to reach February."""
    assert freezes_of_hire((_UNEBA,), months, date(2020, 4, 15), None) == counted


def test_aged_months_lose_the_overlap_with_each_freeze() -> None:
    """19 months of 2013-2014 and 3 of 2016: 22 of 100."""
    later = SeniorityFreeze(valid_from=date(2016, 1, 1), valid_until=date(2016, 4, 1))

    found = months_without_freeze(
        100, (_ABI, later), date(2012, 1, 1), date(2026, 1, 1)
    )

    assert found == 78
