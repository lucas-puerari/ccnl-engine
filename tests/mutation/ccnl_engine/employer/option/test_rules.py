"""The employer's choice of an option, checked against its CCNL and read."""

from __future__ import annotations

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.employer.option.models import PATRON_PERMITS, EmployerOption
from ccnl_engine.employer.option.rules import (
    OPTIONS_FACT,
    check_options,
    option_choice,
    option_issue,
    option_unknown,
)
from ccnl_engine.errors import InvalidInputError

_DEFAULTED = load_ccnl(
    "logistica-trasporto-confetra-viaggiante"
).parameters.employer_options
_OPEN = {
    PATRON_PERMITS: EmployerOption(
        choices=("holiday", "permits"), provenance=_DEFAULTED[PATRON_PERMITS].provenance
    )
}


def test_a_choice_the_ccnl_offers_passes() -> None:
    """Each stated choice is one of the option's."""
    check_options("x", _DEFAULTED, {PATRON_PERMITS: "permits"})
    check_options("x", _DEFAULTED, {PATRON_PERMITS: "holiday"})
    check_options("x", _DEFAULTED, {})
    check_options("x", {}, {})


def test_a_code_the_ccnl_does_not_declare_raises() -> None:
    """The message names the options of the CCNL, or none."""
    with pytest.raises(InvalidInputError) as exc:
        check_options("ccnl-a", _DEFAULTED, {"other": "holiday"})
    assert str(exc.value).startswith(
        "EmployerProfile.options names 'other', which is not an option of "
        "ccnl-a (options: equalisation_element, patron_permits)"
    )
    assert exc.value.field == "EmployerProfile.options"
    assert exc.value.feature == "employer_facts"
    assert exc.value.ruleset == "ccnl-a"
    two = {"b_option": _OPEN[PATRON_PERMITS], "a_option": _OPEN[PATRON_PERMITS]}
    with pytest.raises(InvalidInputError, match=r"\(options: a_option, b_option\)"):
        check_options("ccnl-a", two, {"other": "holiday"})
    with pytest.raises(InvalidInputError) as none:
        check_options("ccnl-b", {}, {PATRON_PERMITS: "holiday"})
    assert str(none.value).startswith(
        "EmployerProfile.options names 'patron_permits', which is not an option "
        "of ccnl-b (options: none)"
    )


def test_a_choice_the_ccnl_does_not_offer_raises() -> None:
    """The message lists the choices in order."""
    with pytest.raises(InvalidInputError) as exc:
        check_options("ccnl-a", _DEFAULTED, {PATRON_PERMITS: "permits_10h"})
    assert str(exc.value).startswith(
        "EmployerProfile.options['patron_permits'] is 'permits_10h', but ccnl-a "
        "offers holiday, permits"
    )
    assert exc.value.field == "EmployerProfile.options"
    assert exc.value.feature == "employer_facts"
    assert exc.value.ruleset == "ccnl-a"


@pytest.mark.parametrize(
    ("declared", "stated", "choice", "unknown"),
    [
        (_DEFAULTED, {}, "holiday", False),
        (_DEFAULTED, {PATRON_PERMITS: "permits"}, "permits", False),
        (_OPEN, {}, None, True),
        (_OPEN, {PATRON_PERMITS: "holiday"}, "holiday", False),
        ({}, {}, None, False),
        ({}, {PATRON_PERMITS: "permits"}, None, False),
    ],
    ids=["default", "stated", "open", "open-stated", "undeclared", "undeclared-stated"],
)
def test_the_choice_that_applies(
    declared: dict[str, EmployerOption],
    stated: dict[str, str],
    choice: str | None,
    *,
    unknown: bool,
) -> None:
    """Stated, else the default; only a declared option is read."""
    assert option_choice(declared, stated, PATRON_PERMITS) == choice
    assert option_unknown(declared, stated, PATRON_PERMITS) is unknown


def test_the_issue_of_a_missing_choice() -> None:
    """An incomplete issue naming the options fact."""
    issue = option_issue("some_option", "leave", "nothing is paid")
    assert issue.code == "option_some_option_unknown"
    assert issue.capability == "leave"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == OPTIONS_FACT == "options"
    assert issue.message == (
        "the CCNL leaves the employer to choose 'some_option' and fixes no "
        "default, and the employer states no choice: nothing is paid; state "
        "EmployerProfile.options['some_option']"
    )
