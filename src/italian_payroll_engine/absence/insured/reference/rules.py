"""Work-injury top-ups measured on pay outside the current run.

Operai florovivaisti art. 62: "una indennità giornaliera pari alla differenza
tra la indennità di legge e il salario giornaliero contrattuale relativo al
profilo professionale di appartenenza, in vigore al 1° febbraio dell'anno in
corso".  The wage is the minimo, the contratto provinciale and the increments,
which art. 54 counts "ad ogni effetto per il calcolo delle indennità", as in the
sickness of the same article and in the CISOA of art. 64.  The deduction, the first
three days and the pay INAIL counts stay on the pay of the month.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.probation.rules import law_alone
from italian_payroll_engine.absence.insured.weather.farm.rules import contractual_wage
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms

__all__ = [
    "WAGE_UNKNOWN",
    "insurer_basis_issues",
    "on_february_wage",
    "on_prior_net_pay",
    "paid_by_fund",
]

#: The wage of 1 February the top-up is measured on is not known.
WAGE_UNKNOWN = "injury_reference_wage_unknown"
_FACT = "contractual_wage_by_year"


def _daily(terms: InsuredTerms, divisor: Decimal, monthly: Decimal) -> Decimal:
    ratio = Decimal(1) if terms.part_time is None else terms.part_time
    return money(monthly * ratio / divisor)


def _unknown() -> CalculationIssue:
    return CalculationIssue(
        code=WAGE_UNKNOWN,
        message=(
            "the CCNL tops the injury up to the contractual daily wage of 1 February "
            f"of the year: state WorkInjuryEvent.{_FACT}, with the increments, or "
            "the provincial element in force on that day; the wage of the month is "
            "used meanwhile"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability="workplace_injury",
        cause=IssueCause.FACT,
        fact=_FACT,
    )


def paid_by_fund(rules: InjuryRules, terms: InsuredTerms) -> bool:
    """Whether a cassa extra legem pays the top-up in place of the employer.

    Operai florovivaisti art. 62, last comma: the contratti provinciali "possono
    disporre che le indennità integrative previste dal presente articolo siano
    effettuate a cura degli enti bilaterali territoriali", for their members.

    Returns:
        True for a member of one (``EmployerProfile.extra_legem_fund_member``).
    """
    employer = terms.employer
    member = employer is not None and employer.extra_legem_fund_member
    return (rules.february_wage or rules.conventional_wage) and bool(member)


def on_february_wage(
    rules: InjuryRules | None, terms: InsuredTerms, event: WorkInjuryEvent, year: int
) -> tuple[InjuryRules | None, tuple[CalculationIssue, ...]]:
    """Return ``rules`` with the bands on the wage of 1 February of ``year``.

    Args:
        rules: The injury rules of the worker, ``None`` for the law alone.
        terms: Rules and facts of the run.
        event: The injury, which may state the wage.
        year: Year of the month of the run.

    Returns:
        ``rules`` unchanged when no band is of that wage, else a copy whose
        rates are scaled to its share of the monthly pay; and the issue of a
        wage neither stated nor in the tables of that day.
    """
    pay = terms.pay
    if rules is None or pay is None or not pay.monthly:
        return rules, ()
    if rules.conventional_wage:
        return _on_conventional_wage(rules, terms, event, year, pay)
    if not rules.february_wage:
        return rules, ()
    issues: tuple[CalculationIssue, ...] = ()
    divisor = pay.quota.divisor
    wage = (event.contractual_wage_by_year or {}).get(year)
    if wage is None and terms.february_pay is not None:
        wage = _daily(terms, divisor, terms.february_pay)
    if wage is None:
        chain = terms.hourly_chain or pay.chain
        wage = _daily(terms, divisor, contractual_wage(chain))
        issues = (_unknown(),) if rules.integration_bands else ()
    return _on_daily_wage(rules, wage, pay), issues


def _on_daily_wage(rules: InjuryRules, wage: Decimal, pay: MonthPay) -> InjuryRules:
    """Return the wage-based shares expressed on the current payable units.

    Returns:
        The rule with scaled integration bands.
    """
    if rules.reference_wage_per_insured_day or rules.conventional_wage:
        return rules.model_copy(update={"reference_daily_wage": wage})
    share = wage * pay.quota.divisor / pay.monthly
    bands = tuple(
        band.model_copy(update={"rate": band.rate * share})
        for band in rules.integration_bands
    )
    return rules.model_copy(update={"integration_bands": bands})


def _on_conventional_wage(
    rules: InjuryRules,
    terms: InsuredTerms,
    event: WorkInjuryEvent,
    year: int,
    pay: MonthPay,
) -> tuple[InjuryRules, tuple[CalculationIssue, ...]]:
    """Price a conventional-wage supplement only with the required facts.

    Returns:
        The scaled rule, or statutory pay with the relevant missing-fact notice.
    """
    if not rules.integration_bands:
        return rules, ()
    employer = terms.employer
    if employer is None or employer.extra_legem_fund_member is None:
        fact = "extra_legem_fund_member"
        message = "State whether the employer belongs to the extra legem fund."
    else:
        wage = (event.contractual_wage_by_year or {}).get(year)
        if wage is not None:
            return _on_daily_wage(rules, wage, pay), ()
        fact = _FACT
        message = (
            "State the ministerial conventional daily wage for the province and year."
        )
    return law_alone(rules), (
        CalculationIssue(
            code=WAGE_UNKNOWN,
            message=message,
            status=CalculationStatus.PROVISIONAL,
            capability="workplace_injury",
            cause=IssueCause.FACT,
            fact=fact,
        ),
    )


def insurer_basis_issues(
    rules: InjuryRules | None, event: WorkInjuryEvent, indemnity: Decimal
) -> tuple[CalculationIssue, ...]:
    """Report an estimate used instead of the certified event-month basis.

    Returns:
        A provisional notice only when a net insurer payment was estimated.
    """
    if rules is None or not rules.insurer_net_basis or not indemnity:
        return ()
    if event.insurer_net_daily_pay is not None:
        return ()
    return (
        CalculationIssue(
            code="injury_insurer_net_basis_unknown",
            message="The injury advance uses estimated contribution-net current pay. "
            "State the certified net daily insurer base for the month of the injury, "
            "including extra-month twelfths.",
            status=CalculationStatus.PROVISIONAL,
            capability="workplace_injury",
            cause=IssueCause.FACT,
            fact="insurer_net_daily_pay",
        ),
    )


def on_prior_net_pay(
    rules: InjuryRules | None, pay: MonthPay, event: WorkInjuryEvent
) -> tuple[InjuryRules | None, tuple[CalculationIssue, ...]]:
    """Use a historical net monthly target without changing the insurer base.

    Returns:
        The target expressed on the current payable units, or current rules
        and a non-blocking notice if the historical target is not known.
    """
    if rules is None or not rules.prior_net_pay or rules.integration_rate is None:
        return rules, ()
    net = event.prior_average_net_monthly_pay
    current = pay.monthly + pay.agreed_share
    if net is None or not current:
        return rules, (
            CalculationIssue(
                code="injury_prior_net_pay_fallback",
                message="Historical net pay could not be used. The injury target "
                "uses current ordinary pay; state "
                "WorkInjuryEvent.prior_average_net_monthly_pay when available.",
                status=CalculationStatus.FINAL,
                capability="workplace_injury",
                cause=IssueCause.CONDITION,
                blocks=False,
            ),
        )
    share = pay.grossed(net, net_basis=True) / current
    return rules.model_copy(
        update={"integration_rate": share, "carenza_rate": share}
    ), ()
