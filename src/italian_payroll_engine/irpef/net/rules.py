"""Net annual IRPEF and the withholding of one run.

:func:`net_irpef` gives the imposta netta of a projected annual income: the
gross tax of art. 11 TUIR less the art. 13 and art. 12 TUIR deductions and
the ulteriore detrazione (L. 207/2024 art. 1 c. 6), floored at zero.

The 440 EUR reduction of art. 16-ter c. 5-bis TUIR (inserted by L. 199/2025
art. 1 c. 4) for a reddito complessivo above 200,000 EUR lowers only the
deductions for the oneri detraibili al 19% (medical expenses excluded), the
donations to political parties and the catastrophe insurance premiums.  Of
those the payroll takes in only the letter f) premiums, and
:func:`~italian_payroll_engine.tax_credit.art15.rules.art15_deduction` applies the
reduction to them.  The art. 12 and art. 13 deductions and the ulteriore
detrazione are outside its scope.  An input that brings another of those
oneri into the run must carry the reduction.

:func:`run_withholding` returns the IRPEF of the run: before the last slot
the tax of its pay period under art. 23 c. 2 DPR 600/1973
(:mod:`~italian_payroll_engine.withholding.rules`), on the last slot
the whole balance of the year, the conguaglio of art. 23 c. 3.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.irpef.deduction.rules import work_income_deduction
from italian_payroll_engine.irpef.rules import irpef_gross
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.tax_credit import rules as irpef_credits

if TYPE_CHECKING:
    from italian_payroll_engine.sector.models import YearRules
    from italian_payroll_engine.tax_credit.rules import CreditOutcome

__all__ = ["CapacityTest", "NetIrpef", "net_irpef", "run_withholding"]

_ZERO = Decimal(0)


@dataclass(frozen=True, slots=True)
class CapacityTest:
    """Amounts of the D.L. 3/2020 art. 1 c. 1 test, first period.

    The test asks whether the gross tax on the employment income is above
    the art. 13 c. 1 TUIR deduction of that income.  Pay under a substitute
    tax is outside the reddito complessivo, and counts here alone: "va
    computato nel reddito complessivo da lavoro dipendente, per verificare se
    l'imposta lorda determinata in relazione a quest'ultimo è superiore alla
    relativa detrazione da lavoro dipendente" (AdE circ. 2/E of 24 February
    2026 par. 1, for the renewals, and par. 2 for the 15% regime; circ.
    29/E/2020 par. 1 and circ. 28/E/2016 par. 1.5 for the premi di risultato).

    Attributes:
        substitute_income: Pay of the year under a substitute tax.
        gross: Gross tax on the ordinary taxable and that pay together.
        work_deduction: Art. 13 c. 1 TUIR deduction of the same income.
    """

    substitute_income: Decimal
    gross: Decimal
    work_deduction: Decimal


@dataclass(frozen=True, slots=True)
class NetIrpef:
    """Net annual IRPEF with the amounts it is built from.

    Attributes:
        gross: Imposta lorda, art. 11 TUIR.
        work_deduction: Art. 13 c. 1 TUIR deduction.
        family_deductions: Art. 12 TUIR deductions, computed by the caller.
        ulteriore: Outcome of the ulteriore detrazione, ``None`` when the
            year does not configure it.
        ulteriore_effect: IRPEF the ulteriore detrazione actually removes:
            the net without it less the net with it.  Below the deduction
            when the net is floored at zero.
        foreign_credit: Credit for foreign taxes (art. 165 TUIR) deducted
            from the imposta netta, at most :attr:`net_before_credit`.
        art15: Art. 15 TUIR deduction the conguaglio takes into account.
        test: Gross tax and work deduction the trattamento integrativo
            compares up to 15,000 EUR, the pay under a substitute tax included.
    """

    gross: Decimal
    work_deduction: Decimal
    family_deductions: Decimal
    ulteriore: CreditOutcome | None
    ulteriore_effect: Decimal = _ZERO
    foreign_credit: Decimal = _ZERO
    art15: Decimal = _ZERO
    test: CapacityTest | None = None

    @property
    def tested(self) -> CapacityTest:
        """The test amounts: :attr:`test`, else those without substitute pay."""
        return self.test or CapacityTest(_ZERO, self.gross, self.work_deduction)

    @property
    def total_deductions(self) -> Decimal:
        """Sum of the art. 13, art. 12, ulteriore and art. 15 deductions."""
        ulteriore = _ZERO if self.ulteriore is None else self.ulteriore.amount
        return self.work_deduction + self.family_deductions + ulteriore + self.art15

    @property
    def net_before_credit(self) -> Decimal:
        """Imposta netta: gross less the deductions, at least zero."""
        return max(_ZERO, self.gross - self.total_deductions)

    @property
    def net(self) -> Decimal:
        """Net IRPEF due: the imposta netta less the foreign tax credit."""
        return self.net_before_credit - self.foreign_credit


def net_irpef(
    taxable: Decimal,
    rules: YearRules,
    *,
    family_deductions: Decimal,
    eligible_work_days: int,
    fixed_term: bool,
    other_income: Decimal = _ZERO,
    substitute_income: Decimal = _ZERO,
) -> NetIrpef:
    """Return the net annual IRPEF of ``taxable``.

    Args:
        taxable: Annual IRPEF taxable income.
        rules: Year rules.
        family_deductions: Annual art. 12 TUIR deductions.
        eligible_work_days: Days of employment in the tax year, at most 365.
        fixed_term: Whether an employment of the year is fixed-term, which
            raises the minimum of the art. 13 deduction (c. 1 lett. a) TUIR),
            proportioned to the days in the withholding.
        other_income: Reddito complessivo beyond this employment, stated
            by the worker, which the art. 13 TUIR deduction and the
            ulteriore detrazione (L. 207/2024 art. 1 c. 6, the exempt share
            of c. 9 included) read with it: the withholding agent measures
            them on its own pay only without another indication of the
            worker (AdE circ. 15/E/2007 par. 2.1).
        substitute_income: Pay of the year under a substitute tax, which
            only :class:`CapacityTest` reads.  That test leaves out
            ``other_income`` on both sides: it is on employment income.

    Returns:
        The net IRPEF and its components.
    """
    gross = irpef_gross(taxable, rules)
    work = work_income_deduction(
        taxable + other_income,
        eligible_work_days,
        constants=rules.work_deduction,
        fixed_term=fixed_term,
    )
    ulteriore = (
        None
        if rules.ulteriore_detrazione is None
        else irpef_credits.ulteriore_detrazione_outcome(
            taxable + other_income, rules.ulteriore_detrazione, eligible_work_days
        )
    )
    effect = _ZERO
    if ulteriore is not None:
        without = work + family_deductions
        effect = max(_ZERO, gross - without) - max(
            _ZERO, gross - without - ulteriore.amount
        )
    tested = taxable + substitute_income
    test = CapacityTest(
        substitute_income,
        irpef_gross(tested, rules),
        work_income_deduction(
            tested,
            eligible_work_days,
            constants=rules.work_deduction,
            fixed_term=fixed_term,
        ),
    )
    return NetIrpef(gross, work, family_deductions, ulteriore, effect, test=test)


def run_withholding(
    net_annual: Decimal,
    withheld: Decimal,
    remaining: int,
    period: Decimal,
    carried: Decimal = _ZERO,
) -> Decimal:
    """Return the IRPEF the run withholds.

    Args:
        net_annual: Net annual IRPEF on the projection, the final taxable
            income on the last slot.
        withheld: IRPEF withheld in the tax year before the run.
        remaining: Withholding slots not yet paid, the run included.
        period: IRPEF of the pay period of the run (art. 23 c. 2).
        carried: IRPEF due on earlier runs that their pay did not cover,
            withheld in full on this run.

    Returns:
        On the last slot the whole balance, which is negative for a refund.
        Before it, the IRPEF of the period plus the carried IRPEF.
    """
    if remaining == 1:
        return money(net_annual - withheld)
    return period + carried
