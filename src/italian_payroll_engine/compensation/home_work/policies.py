"""The month of a home worker, paid by the piecework tariffs.

The caller states what the work of the month earned by the tariffs
(``PeriodFacts.home_work``): it takes the place of the monthly pay, whatever
the days employed.  A full tariff already holds the paga base and the indennità
accessorie, so nothing of the table is added; only the elements owed in place
of the bilateral funds are, a sum for each worker.  The CCNL adds its
percentages (Comunicazione art. 54 point 6):

- the tariffs are brought up to the hourly pay of an inside worker plus the
  minimum gain, on the hours their measured times give;
- the percentage in place of the thirteenth, the ferie and the holidays and
  the refund of the expenses are on the whole pay, the elements of the funds
  included ("su tutti gli istituti retributivi [...] escluso il TFR", art. 17
  n. 4);
- the one in place of the TFR is on the pay of the tariffs, so brought up.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.home_work.rules import (
    check_home_worker,
    home_work_clause,
    reject_home_work,
)
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.fund.health.alternative.pay.rules import element_code
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.variable_pay.commission.rules import with_commission

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
    from italian_payroll_engine.compensation.home_work.models import HomeWorkRules
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "EXPENSES",
    "HOURS_UNKNOWN",
    "INDIRECT",
    "PAID_BY_TARIFF",
    "PAY_UNKNOWN",
    "HomeWorkBasis",
    "home_work_basis",
    "home_work_tfr",
]

#: Allowance in place of the thirteenth, the ferie and the holidays.
INDIRECT = "home_work_indirect"
#: Allowance that refunds the machines, the premises and the energy.
EXPENSES = "home_work_expenses"
INCAPACITY = "home_work_incapacity"
#: Reason of a ``base_salary`` decision paid by the tariffs.
PAID_BY_TARIFF = "pay_chain_paid_by_home_work_tariffs"
#: Reason of a ``base_salary`` decision without the pay by the tariffs.
PAY_UNKNOWN = "home_work_pay_unknown"
#: Issue of tariffs that cannot be compared with the minimum gain.
HOURS_UNKNOWN = "home_work_hours_unknown"
_INDIRECT_TEXT = "home work, in place of thirteenth, ferie and holidays"
_EXPENSES_TEXT = "home work, refund of machines, premises and energy"
_INCAPACITY_TEXT = "home work, flat compensation for periods of incapacity"
_PAY_TEXT = (
    "a home worker is paid by the piecework tariffs, and the run does not state "
    "what they come to: the pay of the month is undetermined, the amounts shown "
    "leave it out; state PeriodFacts.home_work, with a tariff_pay of zero for a "
    "month without work"
)
_HOURS_TEXT = (
    "the tariffs yield a home worker at least {gain:.0%} more than the hourly pay "
    "of an inside worker, and the hours of their measured times are not stated: "
    "the run pays the tariffs without comparing them; state "
    "HomeWorkFacts.measured_hours"
)
_ZERO = Decimal(0)


@dataclass(frozen=True, kw_only=True)
class HomeWorkBasis(HourlyBasis):
    """What a run pays a home worker.

    Attributes:
        rules: The clause of the CCNL.
        facts: What the work of the month earned, ``None`` when not stated.
        fund_elements: Codes of the elements owed in place of the funds.
    """

    rules: HomeWorkRules
    facts: HomeWorkFacts | None
    fund_elements: frozenset[str] = frozenset()

    @property
    def by_hours(self) -> bool:
        """Whether the pay follows the hours worked: the tariffs do not."""
        return False

    @property
    def by_piece(self) -> bool:
        """Whether the tariffs of the home work pay the worker: they do."""
        return True

    @property
    def nothing_due(self) -> bool:
        """Whether the month has no work."""
        facts = self.facts
        return facts is not None and not (
            facts.tariff_pay
            or facts.measured_hours
            or facts.tariff_minutes
            or facts.night_hours
            or facts.holiday_hours
            or facts.night_holiday_hours
        )

    @property
    def missing(self) -> bool:
        """Whether the pay by the tariffs is not stated."""
        return self.facts is None

    @property
    def reason(self) -> str:
        """Reason of the ``base_salary`` decision."""
        return PAY_UNKNOWN if self.missing else PAID_BY_TARIFF

    def inputs(self) -> dict[str, Decimal | str]:
        """Return the decision inputs of the run.

        Returns:
            The pay by the tariffs, their hours, the divisor of the hour of an
            inside worker and the minimum gain.
        """
        facts, gain = self.facts, self.rules.minimum_gain
        hours = None if facts is None else facts.measured_hours
        return {
            "tariff_pay": "none" if facts is None else facts.tariff_pay,
            "measured_hours": "none" if hours is None else hours,
            "hourly_divisor": self.divisor,
            "minimum_gain": "none" if gain is None else gain,
        }

    def issue(self) -> CalculationIssue | None:
        """Return the issue of the pay or of the hours not stated.

        Returns:
            An incomplete missing-fact issue, ``None`` when the run knows what
            it pays: the hours count only for a CCNL with a minimum gain, on
            tariffs that pay something.
        """
        facts, gain = self.facts, self.rules.minimum_gain
        if facts is None:
            code, message = PAY_UNKNOWN, _PAY_TEXT
        elif gain is not None and facts.measured_hours is None and facts.tariff_pay:
            code, message = HOURS_UNKNOWN, _HOURS_TEXT.format(gain=gain)
        else:
            return None
        return CalculationIssue(
            code=code,
            capability="base_salary",
            message=message,
            status=CalculationStatus.INCOMPLETE,
            fact="home_work" if facts is None else "measured_hours",
        )

    def _pay(self, facts: HomeWorkFacts, base: Decimal) -> Decimal:
        """Return the pay of the tariffs, brought up to the minimum gain.

        Args:
            facts: What the work of the month earned.
            base: Monthly minimo of the level.

        Returns:
            The tariffs, or the hours at the pay of an inside worker plus the
            minimum gain when higher.
        """
        gain = self.rules.minimum_gain
        tariff = facts.tariff_pay
        if facts.tariff_minutes is not None:
            minute = base / self.divisor / 60 * (1 + (facts.piecework_share or _ZERO))
            minute += (facts.daily_ancillary or _ZERO) / 480
            tariff += facts.tariff_minutes * minute
        if gain is not None and facts.measured_hours is not None:
            least = base * facts.measured_hours * (1 + gain) / self.divisor
            tariff = max(tariff, least)
        return money(tariff)

    def apply(self, chain: MonthlyPayChain) -> MonthlyPayChain:
        """Return what the run pays of ``chain``, the table pay of a month.

        Returns:
            The pay of the tariffs as base, the elements in place of the funds
            and the percentages; a zero chain without the tariffs or in a month
            without work, as for an inside worker absent the whole month.
        """
        if self.facts is None or self.nothing_due:
            return chain.scaled(_ZERO)
        pay = self._pay(self.facts, chain.base)
        hours = (
            (self.facts.night_hours, self.rules.night_share),
            (self.facts.holiday_hours, self.rules.holiday_share),
            (self.facts.night_holiday_hours, self.rules.night_holiday_share),
        )
        premium = money(
            sum((count * (share or _ZERO) for count, share in hours), _ZERO)
            * chain.base
            / self.divisor
        )
        elements = tuple(
            (a, amount)
            for a, amount in chain.allowances
            if a.code in self.fund_elements
        )
        whole = pay + premium + sum((amount for _, amount in elements), _ZERO)
        paid = replace(chain, base=pay, seniority=_ZERO, allowances=elements)
        paid = with_commission(
            paid,
            premium,
            "home_work_night_holiday",
            "Indispensable home-work hours",
            tfr=False,
        )
        indirect = money(whole * self.rules.indirect_share)
        paid = with_commission(paid, indirect, INDIRECT, _INDIRECT_TEXT)
        if self.rules.incapacity_share is not None:
            incapacity = money(whole * self.rules.incapacity_share)
            paid = with_commission(paid, incapacity, INCAPACITY, _INCAPACITY_TEXT)
        expenses = money(whole * (self.rules.expenses_share or _ZERO))
        return with_commission(paid, expenses, EXPENSES, _EXPENSES_TEXT)

    def recurring(self, chain: MonthlyPayChain) -> MonthlyPayChain:
        """Return the pay the months to come are expected to have.

        Returns:
            That of the run: the tariffs of the next months are not known, the
            table pay is not what the worker gets, and the conguaglio settles.
        """
        return self.apply(chain)


def home_work_basis(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    day: date,
    category: WorkerCategory | None,
) -> HomeWorkBasis | None:
    """Return what the run pays a home worker.

    Args:
        request: The period request.
        ccnl: The contract of the run.
        day: First day of the month, of the hourly divisor.
        category: Category of the worker.

    Returns:
        The basis, ``None`` for any other worker.  The facts of home work are
        refused for another worker, and so is what a home worker is not owed
        (:func:`~italian_payroll_engine.compensation.home_work.rules.check_home_worker`).
    """
    rules, facts = home_work_clause(ccnl, request.roles), request.home_work
    if rules is None:
        if facts is not None:
            reject_home_work(
                "PeriodFacts.home_work",
                f"stated for a worker {ccnl.meta.ccnl_id} does not pay as a home "
                "worker: the role in Employment.roles is missing or not of the CCNL",
            )
        return None
    check_home_worker(request, category)
    if facts is not None:
        for name, share in (
            ("night_hours", rules.night_share),
            ("holiday_hours", rules.holiday_share),
            ("night_holiday_hours", rules.night_holiday_share),
        ):
            if getattr(facts, name) and share is None:
                reject_home_work(
                    f"HomeWorkFacts.{name}",
                    "the agreement has no premium for these home-work hours",
                )
    return HomeWorkBasis(
        hours=None,
        divisor=ccnl.parameters.hourly_divisor.value_at(day),
        rules=rules,
        facts=facts,
        fund_elements=frozenset(
            element_code(fund) for fund in ccnl.parameters.health_funds
        ),
    )


def home_work_tfr(ctx: RunContext) -> Decimal:
    """Return the TFR quota a home worker accrues on the run.

    Returns:
        The percentage in place of the TFR on the pay of the tariffs, before
        the contribution of L. 297/1982 art. 3 c. 16; zero for any other
        worker.
    """
    basis = ctx.proration.hourly
    if not isinstance(basis, HomeWorkBasis):
        return _ZERO
    premium = sum(
        (
            amount
            for allowance, amount in ctx.chain.allowances
            if allowance.code == "home_work_night_holiday"
        ),
        _ZERO,
    )
    return money((ctx.chain.base + premium) * basis.rules.tfr_share)
