"""Handler of the travel allowance (indennità di trasferta)."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _ZERO, _require_resolution
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.agreed.rules import paid_share
from italian_payroll_engine.variable_pay.travel.host.rules import host_supplement
from italian_payroll_engine.variable_pay.travel.hours.rules import (
    travel_hours_pay,
    travel_wage,
    unstated_hours,
)
from italian_payroll_engine.variable_pay.travel.monthly.rules import monthly_receipts
from italian_payroll_engine.variable_pay.travel.relocation.rules import (
    RelocationAssessment,
    relocated,
    relocation_assessment,
)
from italian_payroll_engine.variable_pay.travel.replaced.rules import replaced_pay
from italian_payroll_engine.variable_pay.travel.rules import (
    capped,
    discounted_daily,
    divided_band,
    mission_discount,
    tfr_part,
    unstated_duration,
)
from italian_payroll_engine.variable_pay.travel.trip.rules import trip_overtime
from italian_payroll_engine.working_time.travel.mission.rules import mission_daily
from italian_payroll_engine.working_time.travel.receipts.rules import meal_daily
from italian_payroll_engine.working_time.travel.rules import (
    band_hours,
    band_series,
    fixed_amount,
    fuel_refund_parts,
    share_amount,
    short_mission,
)

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.models import TravelAllowanceRules
    from italian_payroll_engine.variable_pay.travel.inputs import (
        DocumentedRefund,
        TravelAllowanceEvent,
    )
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

__all__ = ["TravelAllowanceAssessment", "_handle_travel_allowance"]

_FEATURE = "travel_allowance"
_KIND = "travel_allowance_item"


@dataclass(frozen=True)
class TravelAllowanceAssessment:
    """Exempt and taxable parts of one block of trasferta days.

    Attributes:
        event: The block of days.
        rules: Daily caps of art. 51 c. 5 TUIR of the tax year.
        tax_year: Tax year of the run, the rule version without a ruleset.
        daily_amount: Allowance of each day, the CCNL's for its hours away;
            ``None`` takes the event's.
        receipts: Number of days paid only on receipts and the capped daily refund.
    """

    event: TravelAllowanceEvent
    rules: TravelAllowanceRules
    tax_year: int
    daily_amount: Decimal | None = None
    receipts: tuple[int, Decimal] = (0, _ZERO)

    @property
    def daily(self) -> Decimal:
        """Allowance of each day."""
        if self.daily_amount is not None:
            return self.daily_amount
        return self.event.daily_amount or _ZERO

    @property
    def cap(self) -> Decimal:
        """Exempt daily cap: zero within the comune."""
        event = self.event
        if not event.outside_municipality:
            return _ZERO
        return self.rules.cap(abroad=event.abroad, meals_lodging=event.meals_lodging)

    @property
    def gross(self) -> Decimal:
        """Allowance of the block: the days times the daily amount."""
        days, refund = self.receipts
        return money(self.daily * (self.event.days - days) + refund * days)

    @property
    def exempt(self) -> Decimal:
        """Part within the cap plus documented meal and lodging refunds away."""
        days, refund = self.receipts
        exempt = min(self.daily, self.cap) * (self.event.days - days)
        if self.event.outside_municipality:
            exempt += refund * days
        return money(exempt)

    @property
    def taxable(self) -> Decimal:
        """Part above the cap."""
        return self.gross - self.exempt

    @property
    def reason_code(self) -> str:
        """Why the part is exempt or not."""
        if self.event.not_travelled:
            return "not_travelled"
        if not self.event.outside_municipality:
            return "within_municipality"
        return "above_cap" if self.taxable else "within_cap"

    def decision(self) -> CalculationDecision:
        """Return the ``travel_allowance`` decision of the block.

        Returns:
            A final decision whose amount is the taxable part.
        """
        rules, event = self.rules, self.event
        ruleset = rules.ruleset
        return CalculationDecision(
            capability=_FEATURE,
            status=CalculationStatus.FINAL,
            reason_code=self.reason_code,
            rule=_FEATURE if ruleset is None else ruleset.id,
            rule_version=str(self.tax_year) if ruleset is None else ruleset.version,
            inputs={
                "days": str(event.days),
                "daily_amount": self.daily,
                "outside_municipality": str(event.outside_municipality).lower(),
                "abroad": str(event.abroad).lower(),
                "meals_lodging": event.meals_lodging,
                "daily_cap": self.cap,
                "exempt_amount": self.exempt,
                "hours_away": "none" if event.hours_away is None else event.hours_away,
                **(
                    {
                        "receipt_days": str(self.receipts[0]),
                        "daily_refund": self.receipts[1],
                    }
                    if self.receipts[0]
                    else {}
                ),
                **(
                    {"mission_hours": event.mission_hours}
                    if event.mission_hours is not None
                    else {}
                ),
                **(
                    {"mission_days": str(event.mission_days)}
                    if event.mission_days is not None
                    else {}
                ),
                **({"habitual_travel": "true"} if event.habitual_travel else {}),
                **({"mission_over_month": "true"} if event.mission_over_month else {}),
                **(
                    {"mission_over_two_months": "true"}
                    if event.mission_over_two_months
                    else {}
                ),
            },
            source=None if rules.provenance is None else rules.provenance.location,
            amount=self.taxable,
        )


def _daily_amount(event: TravelAllowanceEvent, terms: TravelTerms | None) -> Decimal:
    """Return the allowance of each day: the event's or the CCNL's.

    Returns:
        ``daily_amount``, else the CCNL amount of the span of ``hours_away``
        (zero below the first span, for a category the CCNL leaves out and
        within the comune when it pays only a trasferta outside it).

    Raises:
        MissingRuleError: When the event has no amount and the CCNL none.
    """
    if event.daily_amount is not None:
        return event.daily_amount
    rules = None if terms is None else terms.resolved(event.event_date)
    if terms is None or rules is None:
        msg = "the CCNL of the run has no travel allowance amounts: state daily_amount"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    mission = rules.mission_expenses
    if mission is not None:
        return (
            mission.special_daily.value_at(event.event_date)
            if event.special_mission
            else _ZERO
        )
    if event.special_mission:
        msg = "the CCNL has no special mission allowance"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    if (
        not terms.entitled(rules, event.event_date)
        or short_mission(event, rules)
        or (rules.outside_municipality_only and not event.outside_municipality)
    ):
        return _ZERO
    level = None if terms.hourly is None else terms.hourly.level_code
    special = fixed_amount(event, rules, terms.ruleset, level)
    if special is not None:
        return special
    if rules.daily_share is not None:
        share = rules.daily_share
        monthly = terms.share_base(share, event.event_date)
        return share_amount(
            event,
            share,
            monthly,
            rota=terms.rota,
            discount=mission_discount(event, rules),
        )
    return _band_daily_amount(event, rules, terms)


def _band_daily_amount(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance, terms: TravelTerms
) -> Decimal:
    """Resolve the duration band and the applicable mission discount.

    Returns:
        The discounted daily amount, or zero below the first band.

    Raises:
        MissingRuleError: When the exact mission duration is unpriced.
    """
    hours = band_hours(event, rules)
    band = rules.band_of(hours)
    if (
        band is None
        and rules.mission_duration
        and any(
            span.hours_from_exclusive and hours == span.hours_from
            for span in rules.bands
        )
    ):
        msg = "the CCNL does not state an allowance at this exact mission duration"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    if band is None:
        return _ZERO
    series = band_series(band, event)
    with rule_scope(ruleset=terms.ruleset, feature=_FEATURE):
        daily = series.value_at(event.event_date)
    if rules.bands_divisor is not None:
        monthly = terms.monthly("pay", rules.bands_excluded)
        daily = divided_band(event, rules, daily, monthly)
    daily = mission_daily(event, rules.mission_diaria, daily)
    return discounted_daily(event, rules, daily)


def _tax(ctx: _EventHandlerCtx) -> tuple[TravelAllowanceRules, int]:
    """Return the travel rules and the tax year of the run.

    Returns:
        The caps of art. 51 TUIR and the tax year.

    Raises:
        ValueError: When the run carries no travel allowance rules.
    """
    if ctx.travel_allowance is None:
        msg = "the travel allowance rules of the tax year are not loaded"
        raise ValueError(msg)
    return ctx.travel_allowance, ctx.tax_year


def _refund(
    event: TravelAllowanceEvent,
    ctx: _EventHandlerCtx,
    refund: Decimal,
    exempt: Decimal,
    decision: CalculationDecision,
) -> EventEffect:
    """Post an actual expense repayment without applying the diaria caps.

    Returns:
        The item, cash posting, tax deltas and decision, without TFR accrual.
    """
    taxable = refund - exempt
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    item = TravelAllowanceItem(
        item_id=ctx.evt_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(event.days),
        amount=refund,
        exempt_amount=exempt,
        taxable_amount=taxable,
    )
    return EventEffect(
        items=[item],
        intents=[
            PostingIntent(
                entry_id=f"cash_{ctx.evt_id}",
                source_item_id=ctx.evt_id,
                pay_item_kind=_KIND,
                account=AccountKind.CASH_EARNINGS,
                amount=refund,
                policy_decision_id=resolution.policy_id,
            )
        ],
        inps_delta=taxable,
        irpef_delta=taxable,
        decisions=[decision],
    )


def _meal_refund(event: TravelAllowanceEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Calculate an approved meal refund with the contract's duration cap.

    Returns:
        The refund as cash, taxable only inside the municipality.

    Raises:
        MissingRuleError: When the agreement has no documented meal clause.
    """
    terms = ctx.ccnl_travel
    rules = None if terms is None else terms.resolved(event.event_date)
    mission = None if rules is None else rules.mission_expenses
    if mission is None:
        msg = "the CCNL has no documented meal cap"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    gross = money(meal_daily(event, mission) * event.days)
    taxable = _ZERO if event.outside_municipality else gross
    decision = _expense_decision(
        event, ctx, ("meal_reimbursement", gross), taxable, "documented_meal_refund"
    )
    return _refund(event, ctx, gross, gross - taxable, decision)


def _expense_decision(
    event: TravelAllowanceEvent,
    ctx: _EventHandlerCtx,
    expense: tuple[str, Decimal],
    taxable: Decimal,
    reason: str,
) -> CalculationDecision:
    """Explain an expense repaid under the tax rules of the travel allowance.

    Returns:
        The decision with the name and the amount of the expense.
    """
    name, refund = expense
    rules, year = _tax(ctx)
    return replace(
        TravelAllowanceAssessment(event, rules, year, _ZERO).decision(),
        reason_code=reason,
        inputs={
            name: refund,
            "outside_municipality": str(event.outside_municipality).lower(),
        },
        amount=taxable,
    )


def _mileage_refund(event: TravelAllowanceEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Post the approved exempt vehicle expense.

    Returns:
        The cash payment and its exemption decision.
    """
    refund = present(event.mileage_reimbursement)
    decision = _expense_decision(
        event,
        ctx,
        ("mileage_reimbursement", refund),
        _ZERO,
        "documented_vehicle_refund",
    )
    return _refund(event, ctx, refund, refund, decision)


def _documented_refund(
    event: TravelAllowanceEvent, ctx: _EventHandlerCtx, refund: DocumentedRefund
) -> EventEffect:
    """Post the approved contractual expense with the caller's tax split.

    Returns:
        The cash payment, tax deltas and contractual decision.

    Raises:
        MissingRuleError: When the caller's code is not a documented clause.
    """
    terms = ctx.ccnl_travel
    rules = None if terms is None else terms.resolved(event.event_date)
    clause = None if rules is None else rules.documented_refunds.get(refund.code)
    if clause is None:
        msg = f"the CCNL has no documented refund clause {refund.code!r}"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    gross, exempt = money(refund.amount), money(refund.exempt_amount)
    decision = CalculationDecision(
        capability=_FEATURE,
        status=CalculationStatus.FINAL,
        reason_code="documented_expense_refund",
        rule=f"work_rules.travel_allowance.documented_refunds.{refund.code}",
        rule_version=ctx.hourly.version,
        source=clause.location,
        inputs={"refund_code": refund.code, "expense": gross, "exempt": exempt},
        amount=gross - exempt,
    )
    return _refund(event, ctx, gross, exempt, decision)


def _handle_travel_allowance(
    event: TravelAllowanceEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Handle a block of trasferta days.

    The whole allowance is cash pay; only the part above the cap (of art. 51
    c. 7 TUIR for a transfer) enters the IRPEF and INPS bases, and the TFR
    base what the event or the CCNL says.

    Returns:
        Handler result with the travel allowance item, its ledger entry, the
        base deltas and the ``travel_allowance`` decision.
    """
    if event.fuel_mileage is not None:
        gross, exempt, source = fuel_refund_parts(event, ctx.ccnl_travel)
        decision = _expense_decision(
            event, ctx, ("fuel_mileage", gross), gross - exempt, "fuel_mileage_refund"
        )
        decision = replace(
            decision, rule="work_rules.travel_allowance.fuel_mileage", source=source
        )
        return _refund(event, ctx, gross, exempt, decision)
    if event.documented_refund is not None:
        return _documented_refund(event, ctx, event.documented_refund)
    if event.mileage_reimbursement is not None:
        return _mileage_refund(event, ctx)
    if event.eligible_meal_expenses is not None:
        return _meal_refund(event, ctx)
    event = relocated(event, ctx.ccnl_travel)
    paid, daily = capped(event, ctx.ccnl_travel, _daily_amount(event, ctx.ccnl_travel))
    hours_pay = travel_hours_pay(event, ctx.ccnl_travel, daily)
    issues = [
        *unstated_hours(event, ctx.ccnl_travel, daily),
        *unstated_duration(event, ctx.ccnl_travel, daily),
        *replaced_pay(event, ctx.ccnl_travel),
    ]
    wage = travel_wage(event, ctx.ccnl_travel, hours_pay)
    daily += _ZERO if wage else hours_pay
    daily *= paid_share(event, ctx.ccnl_travel)
    assessment: TravelAllowanceAssessment | RelocationAssessment = (
        relocation_assessment(paid, *_tax(ctx), daily, ctx.ccnl_travel)
        if event.relocation
        else TravelAllowanceAssessment(
            paid, *_tax(ctx), daily, monthly_receipts(paid, ctx.ccnl_travel, daily)
        )
    )
    gross, taxable = assessment.gross, assessment.taxable
    tfr_base, tfr = tfr_part(event, ctx.ccnl_travel, gross, taxable, hours_pay)
    night = _ZERO if ctx.ccnl_travel is None else ctx.ccnl_travel.night(event)
    wage += trip_overtime(event, ctx.ccnl_travel, gross)
    wage += host_supplement(event, ctx.ccnl_travel, daily)
    gross, taxable = gross + night + wage, taxable + night + wage
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    item = TravelAllowanceItem(
        item_id=ctx.evt_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(event.days),
        amount=gross,
        exempt_amount=assessment.exempt,
        taxable_amount=taxable,
    )
    decision = assessment.decision()
    decision = replace(
        decision,
        inputs={**decision.inputs, "tfr_base": tfr_base, "night_allowance": night},
        amount=taxable,
    )
    return EventEffect(
        items=[item],
        intents=[
            PostingIntent(
                entry_id=f"cash_{ctx.evt_id}",
                source_item_id=ctx.evt_id,
                pay_item_kind=_KIND,
                account=AccountKind.CASH_EARNINGS,
                amount=gross,
                policy_decision_id=resolution.policy_id,
            )
        ],
        inps_delta=taxable,
        irpef_delta=taxable,
        tfr_delta=tfr + night,
        decisions=[decision],
        issues=issues,
    )
