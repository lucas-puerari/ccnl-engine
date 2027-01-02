"""The funds the employer states it pays, and those paid by default.

A fund with an elemento distinto, or one way of a group, is a choice the
employer states (``EmployerProfile.contractual_funds``): left unstated, it
is a missing fact.  A fund ``default_paid`` is posted when the employer
states no funds, with a notice that does not block the run, and only when
named once the employer states them: unnamed, it owes the elemento distinto
it may have (Farmacie art. 49).  A fund ``on_statement``, whose
measure the CCNL leaves to other agreements (Commercio art. 259, with the rate
in ``EmployerProfile.fund_rates``) or whose
payment a worker may refuse (Turismo art. 249), is posted only when named,
with a notice when no funds are stated.  A fund of named provinces is posted
only when the work province is one of them; an unstated province
posts none, with a notice that does not block the run.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.fund.health.association.rules import association_notice
from italian_payroll_engine.fund.health.enrolment.rules import first_enrolment_notice
from italian_payroll_engine.fund.health.first_year.rules import first_year_notice
from italian_payroll_engine.fund.health.fixed_term.rules import idle_year_notice
from italian_payroll_engine.fund.health.probation.rules import arrears_notice
from italian_payroll_engine.fund.health.solidarity.rules import solidarity_notice

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.pay_item.models import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "BY_DEFAULT",
    "CAPABILITY",
    "FACT",
    "IDLE_SHARE",
    "ON_STATEMENT",
    "PROVINCE_UNSTATED",
    "by_default",
    "default_notice",
    "fund_notices",
    "idle_notice",
    "statement_notice",
    "unknown_issue",
]

#: Capability the funds are decided and reported under.
CAPABILITY = "contractual_funds"
#: Public fact the employer states the funds it pays with.
FACT = "contractual_funds"
#: Code of the notice of the funds paid by default.
BY_DEFAULT = "contractual_funds_by_default"
#: Code of the notice of the funds posted only when the employer names them.
ON_STATEMENT = "contractual_funds_on_statement"
#: Code of the notice of a worker's share not withheld in a month not worked.
IDLE_SHARE = "contractual_fund_share_not_withheld"
#: Code of the notice of a fund of named provinces, the work province unstated.
PROVINCE_UNSTATED = "contractual_fund_province_unknown"

_Funds = tuple["ContractualFund", ...]


def by_default(funds: _Funds, stated: frozenset[str] | None) -> _Funds:
    """Return the funds the run pays, less those the employer leaves out.

    Returns:
        ``funds`` without those ``on_statement`` when the employer states
        none; else without the funds of either kind it does not name, but for
        one that owes an element in its place.
    """
    if stated is None:
        return tuple(f for f in funds if not f.on_statement)
    return tuple(
        f
        for f in funds
        if f.code in stated
        or f.alternative is not None
        or not (f.default_paid or f.on_statement)
    )


def statement_notice(
    funds: _Funds, stated: frozenset[str] | None
) -> tuple[CalculationIssue, ...]:
    """Return the notice of the funds the employer has to name.

    Returns:
        A provisional, non-blocking notice naming the funds ``on_statement``
        when the employer states no funds; nothing otherwise.
    """
    named = [f.code for f in funds if f.on_statement]
    if stated is not None or not named:
        return ()
    unrated = any(f.on_statement and f.employer is None for f in funds)
    rate = ", with its rate in EmployerProfile.fund_rates" if unrated else ""
    return (
        CalculationIssue(
            code=ON_STATEMENT,
            message=(
                f"the CCNL provides for {', '.join(named)} and the measure or "
                "the payment depends on facts the run does not hold (a "
                "provincial agreement, the refusal of the worker): nothing "
                "is posted; name it in "
                f"EmployerProfile.contractual_funds if the employer pays it{rate}"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            fact=FACT,
            capability=CAPABILITY,
            blocks=False,
        ),
    )


def default_notice(
    funds: _Funds, stated: frozenset[str] | None
) -> tuple[CalculationIssue, ...]:
    """Return the notice of the funds the run pays by default.

    Returns:
        A provisional, non-blocking notice naming the funds paid by default
        when the employer states no funds; nothing otherwise.
    """
    named = [f.code for f in funds if f.default_paid]
    if stated is not None or not named:
        return ()
    return (
        CalculationIssue(
            code=BY_DEFAULT,
            message=(
                f"the funds {', '.join(named)} are paid by default at the rate "
                "of the CCNL; state EmployerProfile.contractual_funds without "
                "them if the employer pays them otherwise (a provincial Cassa "
                "Edile that collects them in its own rate)"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            fact=FACT,
            capability=CAPABILITY,
            blocks=False,
        ),
    )


def fund_notices(
    ctx: RunContext,
    funds: _Funds,
    stated: frozenset[str] | None,
    items: tuple[PayItem, ...],
) -> tuple[CalculationIssue, ...]:
    """Return the notices of the funds of the run, whose ``items`` are posted.

    Returns:
        Those of :func:`default_notice`, :func:`statement_notice`,
        :func:`idle_notice`, :func:`province_notice`,
        :func:`~italian_payroll_engine.fund.health.enrolment.rules.first_enrolment_notice`,
        :func:`~italian_payroll_engine.fund.health.first_year.rules.first_year_notice`,
        :func:`~italian_payroll_engine.fund.health.fixed_term.rules.idle_year_notice`,
        :func:`~italian_payroll_engine.fund.health.probation.rules.arrears_notice` and
        :func:`~italian_payroll_engine.fund.health.solidarity.rules.solidarity_notice`,
        :func:`~italian_payroll_engine.fund.health.association.rules.association_notice`,
        the funds of the CCNL ``on_statement`` that cover the work province
        and the level and are charged in the month included.
    """
    listed, province = (
        ctx.contract.ccnl.parameters.health_funds,
        ctx.request.work_province,
    )
    level, day = ctx.contract.level.code, ctx.contract.tctx.competence
    paid = tuple(f for f in funds if f.code in (stated or ()))
    here = tuple(
        f
        for f in listed
        if (f.provinces is None or province in f.provinces)
        and (f.levels is None or level in f.levels)
        and f.charged_on(day) is not False
    )
    return (
        *default_notice(funds, stated),
        *statement_notice(here, stated),
        *idle_notice(funds, ctx.proration.idle),
        *first_enrolment_notice(funds, ctx),
        *first_year_notice(funds, ctx),
        *idle_year_notice(paid, ctx),
        *arrears_notice(funds, ctx),
        *solidarity_notice(funds, items, ctx.run_id),
        *association_notice(funds, ctx.request.employer.options),
        *province_notice(listed, province),
    )


def province_notice(
    funds: _Funds, province: str | None
) -> tuple[CalculationIssue, ...]:
    """Return the notice of the funds of named provinces, the province unstated.

    Commercio art. 108 and the Lazio integrativo of 9 December 2024 add the
    Sanimpresa quota to the Fondo Est one for the work in Lazio only.

    Returns:
        A provisional, non-blocking notice naming the funds not posted when
        ``PeriodFacts.work_province`` is not stated; nothing otherwise.
    """
    named = [f.code for f in funds if f.provinces and not f.on_statement]
    if province is not None or not named:
        return ()
    return (
        CalculationIssue(
            code=PROVINCE_UNSTATED,
            message=(
                f"the funds {', '.join(named)} are owed only in some provinces "
                "and the work province is not stated: they are not posted; "
                "state PeriodFacts.work_province"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            fact="work_province",
            capability=CAPABILITY,
            blocks=False,
        ),
    )


def idle_notice(funds: _Funds, idle: bool) -> tuple[CalculationIssue, ...]:
    """Return the notice of the worker's shares a month not worked leaves.

    A health fund is owed for every month of the employment, those of a
    vertical part time not worked included (Fondo Est, FAQ "part time
    verticale": "sia per i mesi di effettivo svolgimento dell'attività
    lavorativa, sia per i mesi non lavorati"); the payslip of such a month
    has no pay to withhold the worker's share from.  A month without pay for
    the events is read alike for a fund that does not suspend its
    contribution (``fund.health.suspension.rules``).

    Returns:
        A provisional, non-blocking notice naming the funds whose worker's
        share is not withheld, on a month not worked; nothing otherwise.
    """
    named = [f.code for f in funds if f.employee is not None]
    if not idle or not named:
        return ()
    return (
        CalculationIssue(
            code=IDLE_SHARE,
            message=(
                "the month has no pay: the employer owes its fixed share of "
                f"the funds {', '.join(named)} it pays, and the share of the "
                "worker is not withheld. The texts are silent and this is our "
                "reading; in the other one the share stays a debt of the "
                "worker, to recover as agreed with the worker"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            capability=CAPABILITY,
            blocks=False,
        ),
    )


def unknown_issue(funds: _Funds) -> CalculationIssue:
    """Return the missing fact of the funds the employer chooses.

    Returns:
        The incomplete ``contractual_funds_unknown`` issue naming them.
    """
    names = ", ".join(f.code for f in funds)
    return CalculationIssue(
        code="contractual_funds_unknown",
        message=(
            f"the CCNL owes the funds {names} for this worker, or an elemento "
            "distinto when the employer does not pay them, and the employer "
            "does not state which it pays: nothing is posted; state "
            "EmployerProfile.contractual_funds (an empty set for none)"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=FACT,
        capability=CAPABILITY,
    )
