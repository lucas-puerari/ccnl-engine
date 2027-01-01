"""Structured validation errors for employment spells."""

from datetime import date

import pytest

from italian_payroll_engine.employment.spell.models import EmploymentSpell, spells_of
from italian_payroll_engine.errors import InvalidInputError


def test_invalid_spell_bounds_identify_the_field_and_feature() -> None:
    """Reversed bounds report the spell and explain the invalid interval."""
    with pytest.raises(InvalidInputError) as raised:
        EmploymentSpell(date(2026, 2, 1), date(2026, 1, 1), False)

    assert raised.value.field == "EmploymentSpell"
    assert raised.value.feature == "employment_spells"
    assert str(raised.value) == (
        "an employment spell runs within one year, first day first; "
        "got 2026-02-01 to 2026-01-01"
    )


def test_invalid_unpaid_days_identify_the_field_and_feature() -> None:
    """An unpaid day outside the spell reports the unpaid-days field."""
    with pytest.raises(InvalidInputError) as raised:
        EmploymentSpell(date(2026, 1, 1), date(2026, 1, 2), False, (date(2026, 1, 3),))

    assert raised.value.field == "EmploymentSpell.unpaid_days"
    assert raised.value.feature == "employment_spells"
    assert str(raised.value) == "unpaid days are distinct days of the spell, in order"


def test_duplicate_spell_first_days_identify_the_field_and_feature() -> None:
    """Duplicate keys report the caller's path and the offending first days."""
    day = date(2026, 1, 1)
    spell = EmploymentSpell(day, day, False)
    with pytest.raises(InvalidInputError) as raised:
        spells_of((spell, spell), "state.spells", 2026)

    assert raised.value.field == "state.spells"
    assert raised.value.feature == "employment_spells"
    assert str(raised.value) == (
        "spells must have distinct first days, in order; "
        "got [datetime.date(2026, 1, 1), datetime.date(2026, 1, 1)]"
    )


def test_wrong_spell_year_identifies_the_field_and_feature() -> None:
    """A spell from another year reports the caller's path and required year."""
    day = date(2026, 1, 1)
    spell = EmploymentSpell(day, day, False)
    with pytest.raises(InvalidInputError) as raised:
        spells_of((spell,), "state.spells", 2027)

    assert raised.value.field == "state.spells"
    assert raised.value.feature == "employment_spells"
    assert str(raised.value) == "every spell must be of the tax year 2027"
