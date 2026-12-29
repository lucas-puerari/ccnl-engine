"""``EmployerProfile.options``: an immutable mapping of strings."""

from __future__ import annotations

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.types import FrozenDict


def test_the_options_default_to_none_stated() -> None:
    """Empty: every option takes the default of the CCNL."""
    profile = EmployerProfile(headcount=Headcount(5))
    assert profile.options == {}
    assert type(profile.options) is FrozenDict


def test_the_stated_options_are_frozen() -> None:
    """A dict passed in is copied into a FrozenDict."""
    stated = {"patron_permits": "permits"}
    profile = EmployerProfile(headcount=Headcount(5), options=stated)
    stated["patron_permits"] = "holiday"
    assert profile.options == {"patron_permits": "permits"}
    assert type(profile.options) is FrozenDict
    with pytest.raises(TypeError):
        profile.options["patron_permits"] = "holiday"


@pytest.mark.parametrize(
    "options",
    [
        ["patron_permits"],
        {"patron_permits": 1},
        {1: "permits"},
        {"patron_permits": " "},
        {"": "permits"},
    ],
    ids=["not-a-mapping", "int-choice", "int-code", "blank-choice", "blank-code"],
)
def test_options_not_a_mapping_of_strings_raise(options: object) -> None:
    """The field and the value are named."""
    with pytest.raises(InvalidInputError) as exc:
        EmployerProfile(headcount=Headcount(5), options=options)  # type: ignore[arg-type]
    assert str(exc.value).startswith(
        "EmployerProfile.options must map option codes to choices, both "
        f"non-blank strings; got {options!r}"
    )
    assert exc.value.field == "EmployerProfile.options"
    assert exc.value.feature == "employer"
