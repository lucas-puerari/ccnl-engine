"""The employer's choice of an option of its CCNL, checked and read.

The choices stated in ``EmployerProfile.options`` are checked against the
options the CCNL declares when the request is built
(:func:`check_options`): a code the CCNL does not declare, or a choice it
does not offer, raises like an unknown sub-sector.  A rule that depends on
an option reads it with :func:`option_choice`: the stated choice, else the
default of the CCNL; with neither, the rule names the missing fact with
:func:`option_issue` when it actually reads the option.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.employer.inputs import EmployerProfile
    from italian_payroll_engine.employer.option.models import EmployerOption

__all__ = [
    "OPTIONS_FACT",
    "check_options",
    "option_choice",
    "option_issue",
    "option_unknown",
]

#: Fact a ``missing_fact`` issue of an option names.
OPTIONS_FACT = "options"
_FIELD = "EmployerProfile.options"


def check_options(
    ccnl_id: str,
    declared: Mapping[str, EmployerOption],
    employer: EmployerProfile,
) -> None:
    """Check each stated choice is one the CCNL offers to the employer.

    Args:
        ccnl_id: The CCNL of the run.
        declared: The options of the CCNL.
        employer: The employer, with its choices (``options``) and its
            section (``legacy_section_applicable``).

    Raises:
        InvalidInputError: When a stated code is not an option of the CCNL,
            its choice is not one of the option's choices, or a firm of the
            legacy section states an alternative of the section in force.
    """
    legacy = employer.legacy_section_applicable
    for code, choice in employer.options.items():
        option = declared.get(code)
        if option is None:
            offered = ", ".join(sorted(declared)) or "none"
            msg = (
                f"{_FIELD} names {code!r}, which is not an option of "
                f"{ccnl_id} (options: {offered})"
            )
            raise InvalidInputError(
                msg, field=_FIELD, feature="employer_facts", ruleset=ccnl_id
            )
        if choice not in option.choices:
            msg = (
                f"{_FIELD}[{code!r}] is {choice!r}, but {ccnl_id} offers "
                f"{', '.join(option.choices)}"
            )
            raise InvalidInputError(
                msg, field=_FIELD, feature="employer_facts", ruleset=ccnl_id
            )
        if legacy and option.in_force_section_only and choice != option.default:
            msg = (
                f"{_FIELD}[{code!r}] is {choice!r}, an alternative {ccnl_id} gives "
                "to the section in force alone, and the employer is of the legacy "
                f"section: {option.default} applies to it"
            )
            raise InvalidInputError(
                msg, field=_FIELD, feature="employer_facts", ruleset=ccnl_id
            )


def option_choice(
    declared: Mapping[str, EmployerOption], stated: Mapping[str, str], code: str
) -> str | None:
    """Return the choice of the option ``code`` that applies.

    Returns:
        The stated choice, else the default of the CCNL; ``None`` when the
        CCNL does not declare ``code`` or declares it without a default and
        the employer states no choice.
    """
    option = declared.get(code)
    if option is None:
        return None
    return stated.get(code, option.default)


def option_unknown(
    declared: Mapping[str, EmployerOption], stated: Mapping[str, str], code: str
) -> bool:
    """Return whether the CCNL declares ``code`` and no choice applies.

    Returns:
        ``True`` when the option has no default and the employer states no
        choice, ``False`` otherwise (also when the CCNL does not declare it).
    """
    return code in declared and option_choice(declared, stated, code) is None


def option_issue(code: str, capability: str, effect: str) -> CalculationIssue:
    """Return the ``missing_fact`` issue of an option without a choice.

    Args:
        code: The option.
        capability: The capability that reads it.
        effect: What the run does without the choice, for the message.

    Returns:
        An incomplete issue naming :data:`OPTIONS_FACT`.
    """
    return CalculationIssue(
        code=f"option_{code}_unknown",
        capability=capability,
        message=(
            f"the CCNL leaves the employer to choose {code!r} and fixes no "
            f"default, and the employer states no choice: {effect}; state "
            f"{_FIELD}[{code!r}]"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=OPTIONS_FACT,
    )
