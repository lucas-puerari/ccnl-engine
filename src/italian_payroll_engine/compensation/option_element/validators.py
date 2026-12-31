"""The issues of option elements whose choice the employer does not state.

With a default in the CCNL the run pays the elements of that choice and
gives a non-blocking notice naming it (Autoferrotranvieri trattamento
integrativo: without a stated company agreement, the 20 EUR the intesa owes
without it); without a default it pays none and names the missing fact.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employer.option.rules import OPTIONS_FACT, option_issue

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["option_element_issues"]

_CAPABILITY = "base_salary"


def option_element_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Return one issue per option the level's elements leave unstated.

    Returns:
        For each option with elements of the level in force paid by an
        unstated choice, a non-blocking notice naming the default the CCNL
        gives, or the ``missing_fact`` issue of an option without one;
        empty when there is none.
    """
    unstated = ctx.contract.option_unstated
    declared = ctx.contract.ccnl.parameters.employer_options
    issues: list[CalculationIssue] = []
    for code in sorted({option for option, _ in unstated}):
        elements = ", ".join(e for option, e in unstated if option == code)
        option = declared.get(code)
        if option is None or option.default is None:
            issues.append(option_issue(code, _CAPABILITY, f"{elements} not paid"))
            continue
        issues.append(
            CalculationIssue(
                code=f"option_{code}_unstated",
                capability=_CAPABILITY,
                message=(
                    f"the elements {elements} of the level depend on the "
                    f"employer's choice of {code!r}, which it does not state: "
                    "the amounts shown take the default of the CCNL, "
                    f"{option.default!r}; "
                    f"state EmployerProfile.options[{code!r}] "
                    f"({', '.join(option.choices)})"
                ),
                status=CalculationStatus.PROVISIONAL,
                fact=OPTIONS_FACT,
                blocks=False,
            )
        )
    return tuple(issues)
