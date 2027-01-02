"""The pay of a transfer (trasferimento) and its exempt part, art. 51 c. 7 TUIR."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import (
    MissingRequiredFactError,
    MissingRuleError,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.models import (
        RelocationRules,
        TravelAllowanceRules,
    )
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms
    from italian_payroll_engine.working_time.travel.relocation.models import (
        RelocationMonths,
        RelocationSettlement,
        RelocationShare,
    )

__all__ = ["RelocationAssessment", "family_daily", "relocated", "relocation_assessment"]

_FEATURE = "travel_allowance"
_ZERO = Decimal(0)


def relocated(
    event: TravelAllowanceEvent, terms: TravelTerms | None
) -> TravelAllowanceEvent:
    """Return the transfer with the days of diaria the CCNL counts.

    Commercio, Protocollo operatori di vendita art. 10: the worker's diaria
    "per giorni 10" without dependants living with them, "per giorni 20 oltre
    un giorno per ogni figlio a carico" with a family; none for the family.
    A CCNL that pays a share of the monthly pay (:class:`RelocationShare`)
    sets the diaria of its first days; one that pays months of pay
    (:class:`RelocationMonths`) pays them as one day, and so does one that pays
    a fixed amount once (:class:`RelocationSettlement`).

    Returns:
        ``event`` with the clause's days and no family when it is a transfer
        of a level the clause names, or with the diaria and the days of the
        share or of the months; else ``event`` unchanged.
    """
    if not event.relocation or terms is None or terms.hourly is None:
        return _trip(event, terms)
    rules = terms.resolved(event.event_date, transfer=event.daily_amount is None)
    share = None if rules is None else rules.relocation_share
    if share is not None:
        return _shared(event, terms, share)
    if rules is not None and rules.relocation_months and event.daily_amount is None:
        return _months_paid(event, rules.relocation_months, terms)
    if rules is not None and rules.relocation_settlement and event.daily_amount is None:
        return _settled(event, rules.relocation_settlement, terms)
    clause = None if rules is None else rules.relocation_days
    if clause is None or terms.hourly.level_code not in clause.levels:
        return event
    family = bool(event.dependants or event.dependent_children)
    days = (
        clause.family + clause.per_child * event.dependent_children
        if family
        else clause.alone
    )
    return replace(event, days=days, dependants=0, dependent_children=0)


def _shared(
    event: TravelAllowanceEvent, terms: TravelTerms, share: RelocationShare
) -> TravelAllowanceEvent:
    """Return a transfer the CCNL pays a share of the monthly pay.

    Returns:
        ``event`` with the TFR rule of the clause when it states none and,
        unless it states its own amount, the diaria and the days of the
        share, the family's part included when the clause sets one.
    """
    if event.tfr_base is None and share.tfr_base is not None:
        event = replace(event, tfr_base=share.tfr_base)
    if event.daily_amount is not None:
        return event
    daily = terms.monthly("pay", share.excluded) * share.rate / share.divisor
    days = min(event.days, share.max_days)
    if share.family_share is None:
        return replace(event, days=days, daily_amount=daily)
    family = event.dependants + event.dependent_children
    daily *= 1 + share.family_share * family
    return replace(
        event, days=days, daily_amount=daily, dependants=0, dependent_children=0
    )


def _months_paid(
    event: TravelAllowanceEvent, clause: RelocationMonths, terms: TravelTerms
) -> TravelAllowanceEvent:
    """Return the transfer as one day worth the months of pay of the clause.

    Returns:
        ``event`` with the amount of the months due with or without
        dependants, reduced with a lodging given by the employer, of the
        hours of each member of the family and of the days of diaria.
    """
    clause = _of_scope(event, clause)
    monthly = terms.monthly("pay", clause.excluded)
    if clause.superminimi:
        monthly += terms.superminimi
    family = event.dependants + event.dependent_children
    months = clause.family if family else clause.alone
    if event.meals_lodging != "none":
        months *= clause.lodged_share
    if clause.member_hours is not None:
        months += family * clause.member_hours / clause.divisor
    amount = money(months * monthly)
    if clause.diaria is not None:
        days = clause.days_family if family else clause.days_alone
        with rule_scope(ruleset=terms.ruleset, feature=_FEATURE):
            amount += money(days * clause.diaria.value_at(event.event_date))
    return replace(
        event,
        days=1,
        daily_amount=amount,
        dependants=0,
        dependent_children=0,
        tfr_base=event.tfr_base or clause.tfr_base,
    )


def _of_scope(
    event: TravelAllowanceEvent, clause: RelocationMonths
) -> RelocationMonths:
    """Return the clause of the distance of the transfer.

    Returns:
        The one of ``relocation_scope``, or ``clause`` at any distance.

    Raises:
        MissingRequiredFactError: When the CCNL pays by the distance and the
            event does not state it.
    """
    if not clause.by_scope:
        return clause
    if event.relocation_scope is None:
        msg = "the CCNL pays a transfer by its distance, which the event leaves out"
        raise MissingRequiredFactError(
            msg,
            feature=_FEATURE,
            remediation="State TravelAllowanceEvent.relocation_scope.",
        )
    return clause.by_scope[event.relocation_scope]


def _settled(
    event: TravelAllowanceEvent, clause: RelocationSettlement, terms: TravelTerms
) -> TravelAllowanceEvent:
    """Return the transfer as one day worth the fixed amount of the clause.

    Returns:
        ``event`` with the amount of a worker with or without a family.
    """
    family = event.dependants + event.dependent_children
    series = clause.family if family else clause.alone
    with rule_scope(ruleset=terms.ruleset, feature=_FEATURE):
        amount = series.value_at(event.event_date)
    return replace(
        event, days=1, daily_amount=amount, dependants=0, dependent_children=0
    )


def _trip(
    event: TravelAllowanceEvent, terms: TravelTerms | None
) -> TravelAllowanceEvent:
    """Return a trasferta the CCNL has an amount for.

    Returns:
        ``event`` unchanged.

    Raises:
        MissingRuleError: When the CCNL pays the transfers alone and the
            event of a trasferta states no amount.
    """
    if event.relocation or event.daily_amount is not None or terms is None:
        return event
    rules = terms.resolved(event.event_date)
    if rules is None or not (rules.relocation_share or rules.relocation_months):
        return event
    if not rules.transfers_alone:
        return event
    msg = "the CCNL of the run pays a diaria of transfers alone: state daily_amount"
    raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)


def family_daily(
    event: TravelAllowanceEvent, terms: TravelTerms | None, daily: Decimal
) -> Decimal:
    """Return the diaria of a day of transfer for the worker and the family.

    Commercio art. 186 b) 4: "una diaria [...] per sé e per ciascun convivente
    a carico; per i figli conviventi a carico la diaria è ridotta a tre
    quinti".  Each diaria is rounded, then summed.

    Returns:
        ``daily`` alone without dependants, else the sum of the diarie.

    Raises:
        MissingRuleError: When dependants move and the CCNL states no diaria
            for them.
    """
    if not (event.dependants or event.dependent_children):
        return daily
    rules = None if terms is None else terms.resolved(event.event_date)
    if rules is None or rules.relocation_child_share is None:
        msg = "the CCNL of the run states no diaria of a transfer for the family"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=_FEATURE,
            remediation="Pass the family's diaria as daily_amount, no dependants.",
        )
    child = money(daily * rules.relocation_child_share)
    share = rules.relocation_dependant_share
    adult = daily if share is None else money(daily * share)
    return daily + adult * event.dependants + child * event.dependent_children


@dataclass(frozen=True)
class RelocationAssessment:
    """Exempt and taxable parts of the diaria of a transfer.

    Attributes:
        event: The days of the transfer.
        rules: The yearly exempt total and share of art. 51 c. 7 TUIR.
        tax_year: Tax year of the run.
        daily: Diaria of each day, the family's included.
    """

    event: TravelAllowanceEvent
    rules: RelocationRules
    tax_year: int
    daily: Decimal

    @property
    def gross(self) -> Decimal:
        """Allowance of the block: the days times the daily amount."""
        return money(self.daily * self.event.days)

    @property
    def cap(self) -> Decimal:
        """Exempt total left for the transfer in the year."""
        total = self.rules.abroad if self.event.abroad else self.rules.italy
        return max(total - self.event.relocation_exempt_used, _ZERO)

    @property
    def exempt(self) -> Decimal:
        """Share of the allowance within the total left."""
        return min(money(self.gross * self.rules.share), self.cap)

    @property
    def taxable(self) -> Decimal:
        """Part that is income."""
        return self.gross - self.exempt

    def decision(self) -> CalculationDecision:
        """Return the ``travel_allowance`` decision of the transfer.

        Returns:
            A final decision whose amount is the taxable part.
        """
        event = self.event
        above = money(self.gross * self.rules.share) > self.cap
        return CalculationDecision(
            capability=_FEATURE,
            status=CalculationStatus.FINAL,
            reason_code="relocation_above_cap" if above else "relocation_within_cap",
            rule=_FEATURE,
            rule_version=str(self.tax_year),
            inputs={
                "days": str(event.days),
                "daily_amount": self.daily,
                "dependants": str(event.dependants),
                "dependent_children": str(event.dependent_children),
                "abroad": str(event.abroad).lower(),
                "exempt_share": self.rules.share,
                "exempt_left": self.cap,
                "exempt_amount": self.exempt,
            },
            source=None
            if self.rules.provenance is None
            else self.rules.provenance.location,
            amount=self.taxable,
        )


def relocation_assessment(
    event: TravelAllowanceEvent,
    rules: TravelAllowanceRules,
    tax_year: int,
    daily: Decimal,
    terms: TravelTerms | None,
) -> RelocationAssessment:
    """Return the assessment of the days of a transfer.

    Returns:
        The family's diaria, taxed as art. 51 c. 7 TUIR.

    Raises:
        MissingRuleError: When the tax year states no exempt part of a
            transfer allowance.
    """
    if rules.relocation is None:
        msg = "the tax year states no exempt part of a transfer allowance"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    return RelocationAssessment(
        event, rules.relocation, tax_year, family_daily(event, terms, daily)
    )
