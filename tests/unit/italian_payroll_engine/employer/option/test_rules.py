"""The employer's choice of an option, checked against its CCNL and read."""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employer.option.models import PATRON_PERMITS, EmployerOption
from italian_payroll_engine.employer.option.rules import (
    OPTIONS_FACT,
    check_options,
    option_choice,
    option_issue,
    option_unknown,
)
from italian_payroll_engine.errors import InvalidInputError

_DEFAULTED = load_ccnl(
    "logistica-trasporto-confetra-viaggiante"
).parameters.employer_options
_OPEN = {
    PATRON_PERMITS: EmployerOption(
        choices=("holiday", "permits"), provenance=_DEFAULTED[PATRON_PERMITS].provenance
    )
}


def _firm(options: dict[str, str], legacy: bool | None = None) -> EmployerProfile:
    return EmployerProfile(
        headcount=Headcount(20), options=options, legacy_section_applicable=legacy
    )


def test_a_choice_the_ccnl_offers_passes() -> None:
    """Each stated choice is one of the option's."""
    check_options("x", _DEFAULTED, _firm({PATRON_PERMITS: "permits"}))
    check_options("x", _DEFAULTED, _firm({PATRON_PERMITS: "holiday"}))
    check_options("x", _DEFAULTED, _firm({}))
    check_options("x", {}, _firm({}))


def test_a_code_the_ccnl_does_not_declare_raises() -> None:
    """The message names the options of the CCNL, or none."""
    with pytest.raises(InvalidInputError) as exc:
        check_options("ccnl-a", _DEFAULTED, _firm({"other": "holiday"}))
    assert str(exc.value).startswith(
        "EmployerProfile.options names 'other', which is not an option of "
        "ccnl-a (options: equalisation_element, patron_permits)"
    )
    assert exc.value.field == "EmployerProfile.options"
    assert exc.value.feature == "employer_facts"
    assert exc.value.ruleset == "ccnl-a"
    two = {"b_option": _OPEN[PATRON_PERMITS], "a_option": _OPEN[PATRON_PERMITS]}
    with pytest.raises(InvalidInputError, match=r"\(options: a_option, b_option\)"):
        check_options("ccnl-a", two, _firm({"other": "holiday"}))
    with pytest.raises(InvalidInputError) as none:
        check_options("ccnl-b", {}, _firm({PATRON_PERMITS: "holiday"}))
    assert str(none.value).startswith(
        "EmployerProfile.options names 'patron_permits', which is not an option "
        "of ccnl-b (options: none)"
    )


def test_a_choice_the_ccnl_does_not_offer_raises() -> None:
    """The message lists the choices in order."""
    with pytest.raises(InvalidInputError) as exc:
        check_options("ccnl-a", _DEFAULTED, _firm({PATRON_PERMITS: "permits_10h"}))
    assert str(exc.value).startswith(
        "EmployerProfile.options['patron_permits'] is 'permits_10h', but ccnl-a "
        "offers holiday, permits"
    )
    assert exc.value.field == "EmployerProfile.options"
    assert exc.value.feature == "employer_facts"
    assert exc.value.ruleset == "ccnl-a"


def test_a_firm_of_the_legacy_section_has_no_alternative() -> None:
    """Art. 60 c. 7 is of Sezione prima: art. 71 has no permits."""
    permits, holiday = {PATRON_PERMITS: "permits"}, {PATRON_PERMITS: "holiday"}
    check_options("x", _DEFAULTED, _firm(permits, legacy=False))
    check_options("x", _DEFAULTED, _firm(permits, legacy=None))
    check_options("x", _DEFAULTED, _firm(holiday, legacy=True))
    check_options("x", _OPEN, _firm(permits, legacy=True))

    with pytest.raises(InvalidInputError) as exc:
        check_options("ccnl-a", _DEFAULTED, _firm(permits, legacy=True))
    assert str(exc.value).startswith(
        "EmployerProfile.options['patron_permits'] is 'permits', an alternative "
        "ccnl-a gives to the section in force alone, and the employer is of the "
        "legacy section: holiday applies to it"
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
