"""The sickness integration a cassa extra legem pays in place of the employer.

Cooperative agricole art. 12 c): "dal 31.12.2015 le cooperative che non
aderiscono a una cassa extra-legem saranno tenute a corrispondere
direttamente agli operai a tempo determinato le integrazioni di malattia e
infortunio di cui agli articoli 62 e 63 del presente CCNL.  Per gli operai
agricoli a tempo indeterminato, le integrazioni di cui agli articoli 62 e
63, in assenza di adesione a casse extra legem saranno corrisposte a
decorrere dal 1° gennaio 2014".  A member employer pays nothing: the cassa
pays the worker outside the payroll.

Operai florovivaisti art. 62: the employer owes 25% of the daily wage, unless the
contratto provinciale has it paid "a cura degli enti bilaterali territoriali -
Casse extra legem" for its members.  Without the fact the employer pays it.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employer.option.models import (
    SICKNESS_FUND,
    SICKNESS_FUND_ABSENT,
)
from italian_payroll_engine.employer.option.rules import option_choice
from italian_payroll_engine.sickness.day.rules import SickDayKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.integration.band.models import (
        IndemnityAdditions,
    )
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay

__all__ = ["MEMBER_FACT", "fund_issues", "fund_rules", "no_fund_additions"]

#: The employer fact that says whether a cassa extra legem pays.
MEMBER_FACT = "extra_legem_fund_member"
_COVERED = frozenset({SickDayKind.CARENZA, SickDayKind.INDEMNIFIED})
_ZERO = Decimal(0)


def fund_rules(
    rules: SicknessRules | None, member: bool | None
) -> tuple[SicknessRules | None, bool]:
    """Return the sickness rules the employer pays, given its membership.

    Args:
        rules: The CCNL sickness rules of the worker, if any.
        member: ``EmployerProfile.extra_legem_fund_member``.

    Returns:
        ``rules`` unchanged when no cassa can pay their integration or the
        employer is not a member; else the rules without the integration
        (no carenza or integration rate and no daily share, the INPS share
        alone), and whether that is for want of the membership.
    """
    if rules is None or member is False:
        return rules, False
    if member and rules.annual_daily_share is not None:
        none = {"annual_daily_share": None, "fixed_term_daily_share": None}
        return rules.model_copy(update=none), False
    if not rules.extra_legem_fund:
        return rules, False
    paid_by_fund = rules.model_copy(
        update={
            "carenza_integration_rate": _ZERO,
            "full_pay_integration_rate": _ZERO,
            "reference_wage_base": False,
        }
    )
    return paid_by_fund, member is None


def no_fund_additions(
    rules: SicknessRules | None, ctx: RunContext
) -> IndemnityAdditions | None:
    """Read the employer's regional fund selection.

    Returns:
        The additions if the regional fund is absent, else ``None``.
    """
    if rules is None or rules.no_fund_additions is None:
        return None
    choice = option_choice(
        ctx.contract.ccnl.parameters.employer_options,
        ctx.request.employer.options,
        SICKNESS_FUND,
    )
    return rules.no_fund_additions if choice == SICKNESS_FUND_ABSENT else None


def fund_issues(pay: EpisodePay, *, unstated: bool) -> tuple[CalculationIssue, ...]:
    """Return the blocker of an integration left out for want of membership.

    Returns:
        A ``missing_fact`` blocker when the membership is unstated and the
        run has a waiting or indemnified day, else an empty tuple.
    """
    if not unstated or all(s.kind not in _COVERED for s in pay.segments):
        return ()
    return (
        CalculationIssue(
            code="missing_fact",
            message=(
                "the sickness integration of the CCNL is paid by a cassa extra "
                "legem to the workers of its members, by the employer "
                "otherwise: state EmployerProfile.extra_legem_fund_member; "
                "the integration is left out meanwhile"
            ),
            status=CalculationStatus.INCOMPLETE,
            fact=MEMBER_FACT,
            capability="sickness",
        ),
    )
