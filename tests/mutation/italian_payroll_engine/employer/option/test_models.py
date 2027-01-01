"""The options a CCNL declares: choices, default and the engine's known codes."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.option.models import (
    KNOWN_OPTIONS,
    PATRON_HOLIDAY,
    PATRON_PERMITS,
    PATRON_REPLACED,
    EmployerOption,
    check_declared,
)

_PROVENANCE = (
    load_ccnl("logistica-trasporto-confetra-viaggiante")
    .parameters.employer_options[PATRON_PERMITS]
    .provenance
)


def _option(*choices: str, default: str | None = None) -> EmployerOption:
    return EmployerOption(choices=choices, default=default, provenance=_PROVENANCE)


def test_the_engine_knows_the_patron_permits_option() -> None:
    """Logistica 38, 60 and 66, 43 G, TPL 2024, tourism 331, Chimica art. 50."""
    assert dict(KNOWN_OPTIONS) == {
        "fund_association_share": frozenset({"due", "not_due"}),
        PATRON_PERMITS: frozenset({"holiday", "permits"}),
        "short_sickness_deductions": frozenset({"applied", "not_applied"}),
        "guarantee_element": frozenset({"cash", "welfare", "not_due"}),
        "integrative_treatment": frozenset({
            "company_agreement",
            "no_agreement",
            "paid_leave",
        }),
        "seasonal_business": frozenset({"ordinary", "seasonal"}),
        "equalisation_element": frozenset({
            "not_due",
            "no_agreement",
            "special_transport",
        }),
        "oil_sector": frozenset({"gpl", "lubricants"}),
        "inail_advance": frozenset({"authorised", "not_authorised"}),
        "regional_sickness_fund": frozenset({
            "ordinary",
            "unestablished",
            "established_nonmember",
        }),
    }
    assert (PATRON_PERMITS, PATRON_HOLIDAY, PATRON_REPLACED) == (
        "patron_permits",
        "holiday",
        "permits",
    )


def test_an_option_without_a_default_is_valid() -> None:
    """No default: the run names the missing choice."""
    option = _option("holiday", "permits")
    assert option.choices == ("holiday", "permits")
    assert option.default is None


def test_the_default_is_one_of_the_choices() -> None:
    """A default outside the choices is rejected."""
    assert _option("holiday", "permits", default="permits").default == "permits"
    with pytest.raises(ValidationError, match=r"default 'x' is not one of"):
        _option("holiday", "permits", default="x")


def test_an_option_of_one_section_needs_a_default() -> None:
    """The firms of the other section take the default."""
    provenance = _option("holiday", "permits").provenance
    kept = EmployerOption(
        choices=("holiday", "permits"),
        default="holiday",
        in_force_section_only=True,
        provenance=provenance,
    )
    assert kept.in_force_section_only
    assert not _option("holiday", "permits").in_force_section_only
    with pytest.raises(
        ValidationError,
        match="an option of the section in force needs a default for the other",
    ):
        EmployerOption(
            choices=("holiday", "permits"),
            in_force_section_only=True,
            provenance=provenance,
        )


def test_the_choices_are_distinct_and_at_least_two() -> None:
    """A repeated choice, or a single one, is no alternative."""
    with pytest.raises(ValidationError, match=r"choices must be distinct; got"):
        _option("holiday", "holiday")
    with pytest.raises(ValidationError, match="at least 2"):
        _option("holiday")


def test_a_declared_option_must_be_one_the_engine_applies() -> None:
    """An unknown code, or a choice the engine ignores, is rejected."""
    check_declared({PATRON_PERMITS: _option("holiday", "permits")})
    check_declared({})
    with pytest.raises(
        ValueError, match=r"^employer option 'other' is not one the engine applies$"
    ):
        check_declared({"other": _option("holiday", "permits")})
    with pytest.raises(
        ValueError,
        match=(
            r"^employer option 'patron_permits' has choices the engine ignores: "
            r"\['a', 'b'\]$"
        ),
    ):
        check_declared({PATRON_PERMITS: _option("holiday", "b", "a")})


def test_the_parameters_reject_an_unknown_option() -> None:
    """The check runs when a CCNL file is read."""
    params = load_ccnl("logistica-trasporto-confetra-viaggiante").parameters
    data = params.model_dump()
    data["employer_options"] = {"other": data["employer_options"][PATRON_PERMITS]}
    with pytest.raises(ValidationError, match="is not one the engine applies"):
        type(params).model_validate(data)


def test_logistica_viaggiante_declares_the_holiday_as_default() -> None:
    """The holiday is the base case of art. 60 c. 1 b) 12), of the travelling staff."""
    ccnl = load_ccnl("logistica-trasporto-confetra-viaggiante")
    option = ccnl.parameters.employer_options[PATRON_PERMITS]
    assert option.choices == ("holiday", "permits")
    assert option.default == "holiday"
    staff = load_ccnl("logistica-trasporto-confetra").parameters.employer_options
    assert PATRON_PERMITS not in staff
