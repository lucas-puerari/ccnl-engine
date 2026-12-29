"""Pay elements a CCNL owes by the employer's choice of one of its options.

Some CCNL tie an element to a fact of the firm and give its alternatives:
the trattamento integrativo of the Autoferrotranvieri (intesa 11 dicembre
2024 p. 2 punto 3) is 40 EUR a month where the company agreement on the
working time is in force, 20 EUR from 1 January 2026 where it is not, and
the company parties may turn those 20 EUR into two paid days off.  The CCNL
declares the alternatives as an employer option
(``parameters.employer_options``) and each allowance names the ``option``
and the ``option_choices`` that pay it.  The run keeps an allowance only
when the choice that applies (``EmployerProfile.options``, else the
default of the CCNL) is one of them; an option without a default and no
stated choice pays none.  The elements of the level left to an unstated
choice are returned with their option, for the issue that names it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.employer.option.rules import option_choice

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employer.option.models import EmployerOption

__all__ = ["with_option_elements"]


def with_option_elements(
    ccnl: CCNL, level_code: str, stated: Mapping[str, str], day: date
) -> tuple[CCNL, tuple[tuple[str, str], ...]]:
    """Return the CCNL without the option elements the employer's choice excludes.

    Args:
        ccnl: The CCNL of the run.
        level_code: Level of the run, whose elements in force on ``day``
            paid by an unstated choice are reported.
        stated: The employer's choices, by option code.
        day: Competence date of the run.

    Returns:
        The CCNL, unchanged when no level has an option element, and the
        option and element codes, sorted, of the option elements of the
        level in force on ``day`` whose option the employer does not state.
    """
    if not any(a.option for lv in ccnl.levels for a in lv.fixed_allowances):
        return ccnl, ()
    declared = ccnl.parameters.employer_options
    unstated = tuple(
        sorted(
            (a.option, a.code)
            for lv in ccnl.levels
            if lv.code == level_code
            for a in lv.fixed_allowances
            if a.option is not None
            and a.option not in stated
            and a.monthly.applies_on(day)
        )
    )
    levels = tuple(_kept(level, declared, stated) for level in ccnl.levels)
    return ccnl.model_copy(update={"levels": levels}), unstated


def _paid(
    allowance: Allowance,
    declared: Mapping[str, EmployerOption],
    stated: Mapping[str, str],
) -> bool:
    if allowance.option is None:
        return True
    choice = option_choice(declared, stated, allowance.option)
    return choice in allowance.option_choices


def _kept(
    level: Level, declared: Mapping[str, EmployerOption], stated: Mapping[str, str]
) -> Level:
    kept = tuple(a for a in level.fixed_allowances if _paid(a, declared, stated))
    if len(kept) == len(level.fixed_allowances):
        return level
    return level.model_copy(update={"fixed_allowances": kept})
