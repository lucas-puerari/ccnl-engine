"""What a public administration pays in a leave, and what it is charged on.

The administration pays a share of the pay the days deduct, not an indemnity
on an insurer's base: INPS circ. 40/2016 par. 1, "le amministrazioni pubbliche
sono tenute a corrispondere al dipendente [...] il 30% della retribuzione
persa".  That pay has the ordinary contributions; the leaves differ in what
the lost part keeps:

- a leave paid whole loses nothing, and is ordinary service (INPS circ.
  81/2015 par. 1.1 lists only the leaves with a reduced pay or none);
- the days of parental leave at a reduced pay keep the whole pay in the TFS
  and TFR base (INPS messaggio 2968/2020: "computati per intero [...] su una
  retribuzione 'virtuale' intera"), and the lost pay in the base of the credit
  and life insurance contributions (circ. 81/2015 par. 1.1);
- a day without any pay keeps the second alone;
- the extraordinary leave pays the pension contributions on what is paid and
  none for the TFS and TFR (Dipartimento della funzione pubblica circ. 1/2012
  par. 3 d: "la contribuzione va calcolata, trattenuta e versata, secondo le
  ordinarie regole, sulla base dei trattamenti corrisposti"; "Il trattamento
  non è invece assoggettato alla contribuzione TFS/TFR").
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from datetime import date

    from italian_payroll_engine.absence.insured.extraordinary.models import (
        ExtraordinaryLeaveRates,
    )
    from italian_payroll_engine.absence.insured.public.models import (
        EmployerPaidLeave,
        PublicLeave,
    )
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "PublicPay",
    "PublicPayer",
    "day_units",
    "excluded_part",
    "extraordinary_share",
    "paid_back",
    "paid_share",
    "parental_shares",
    "part_shares",
    "public_payer",
]

_ZERO = Decimal(0)
_ONE = Decimal(1)
_MONTHS = 12


@dataclass(frozen=True)
class PublicPayer:
    """The administration as the payer of the leaves of its employees.

    Attributes:
        clauses: The leaves its agreement pays.
        pension_rate: Its rate to the pension fund, which the ceiling of the
            extraordinary leave holds.
        day_unsettled: Whether no clause of its agreement says what a day
            without pay takes off (``AbsenceRules.provenance``).
    """

    clauses: tuple[EmployerPaidLeave, ...] = ()
    pension_rate: Decimal = _ZERO
    day_unsettled: bool = False

    def clause(self, leave: PublicLeave) -> EmployerPaidLeave | None:
        """Return the clause on ``leave``.

        Returns:
            ``None`` when the bundle does not hold one.
        """
        return next((c for c in self.clauses if c.leave is leave), None)


@dataclass(frozen=True)
class PublicPay:
    """The pay of a leave in the month.

    Attributes:
        units: CCNL payable units deducted.
        deduction: Pay of those units, deducted.
        paid: What the administration pays of it.
        days: Days of leave.
        outside_tfs: Part of ``deduction`` that leaves the TFS and TFR base.
        figurative: Lost pay in the base of the credit and life insurance
            contributions.
        unpriced: Hours of leave whose hourly pay cannot be derived: none of
            the amounts holds them.
        unpriced_whole: Whether those hours are paid whole, so the month loses
            nothing whatever they are worth.
    """

    units: Decimal
    deduction: Decimal
    paid: Decimal
    days: Decimal
    outside_tfs: Decimal = _ZERO
    figurative: Decimal = _ZERO
    unpriced: Decimal = _ZERO
    unpriced_whole: bool = False


def public_payer(ctx: RunContext) -> PublicPayer | None:
    """Return the payer of the leaves of a public employee.

    Returns:
        ``None`` for a private employer, whose leaves INPS pays.
    """
    ccnl = ctx.contract.ccnl
    if ccnl.meta.tax_sector is not TaxSector.PUBBLICA_AMMINISTRAZIONE:
        return None
    work = ccnl.work_rules
    rules = None if work is None else work.insured_absence
    absence = None if work is None else work.absence_rules
    record = None if absence is None else absence.provenance
    inps = ctx.contract.year_rules.inps
    return PublicPayer(
        () if rules is None else rules.employer_paid,
        _ZERO if inps is None else inps.employer_rate,
        record is None or record.status is not ProvenanceStatus.VERIFIED,
    )


def day_units(pay: MonthPay, days: Iterable[date]) -> dict[date, Decimal]:
    """Return the CCNL payable units of each of ``days``.

    Returns:
        The units, zero for a day the CCNL does not pay.
    """
    return {day: pay.deducted(day, day)[0] for day in days}


def excluded_part(pay: MonthPay, clause: EmployerPaidLeave) -> Decimal:
    """Return the part of the monthly pay the leave of ``clause`` does not keep.

    Returns:
        The allowances of ``clause.not_paid`` the worker has over the monthly
        pay, zero without any.
    """
    codes = () if clause.not_paid is None else clause.not_paid.codes
    out = sum(
        (
            value
            for allowance, value in pay.chain.allowances
            if allowance.code in codes
            and allowance.absence_relevant
            and not allowance.in_kind
        ),
        _ZERO,
    )
    return out / pay.monthly if out else _ZERO


def paid_share(pay: MonthPay, clause: EmployerPaidLeave) -> Decimal:
    """Return the share of the deducted pay the administration pays.

    Returns:
        The share of ``clause``, without the allowances the leave does not keep.
    """
    return clause.share * (_ONE - excluded_part(pay, clause))


def paid_back(
    deduction: Decimal, shares: Mapping[date, Decimal], units: Mapping[date, Decimal]
) -> Decimal:
    """Return the part of ``deduction`` the shares of its days pay.

    Args:
        deduction: Pay deducted for all the days of ``shares``.
        shares: Share of its pay each day keeps.
        units: Payable units, or hours, of each day.

    Returns:
        ``deduction`` in proportion to the units of the days, rounded once:
        all of it when every share is one, zero for days without units.
    """
    total = sum((units[day] for day in shares), _ZERO)
    if not total:
        return _ZERO
    kept = sum((units[day] * share for day, share in shares.items()), _ZERO)
    return money(deduction * kept / total)


def parental_shares(
    rates: Mapping[date, Decimal | None], clause: EmployerPaidLeave, before: int
) -> dict[date, Decimal]:
    """Return the share of its pay each day of a parental leave keeps.

    The first days of the clause are days of the leave of art. 32 D.Lgs.
    151/2001 ("Nell'ambito del congedo parentale previsto"), so they take the
    place of days the law pays at 80% or 30% and do not add to them.

    Args:
        rates: The share the law gives each day, ``None`` beyond the
            indemnified months.
        clause: The clause on the first days.
        before: Days of the child already paid under the clause.

    Returns:
        The share of the clause for the days left, that of the law after.
    """
    left = max((clause.max_days or 0) - before, 0)
    return {
        day: clause.share if index < left else rate or _ZERO
        for index, (day, rate) in enumerate(rates.items())
    }


def part_shares(
    pieces: Mapping[date, tuple[tuple[Fraction, Decimal | None], ...]],
    clause: EmployerPaidLeave,
    before: Decimal,
) -> dict[date, Decimal]:
    """Return the share of its pay each day of a leave by the hour keeps.

    Args:
        pieces: The parts of a day of leave each day takes, with the share
            the law gives them.
        clause: The clause on the first days.
        before: Days of the child already paid under the clause.

    Returns:
        The shares of the parts of each day, weighted by their size.
    """
    left = max(Fraction(clause.max_days or 0) - Fraction(before), Fraction(0))
    shares: dict[date, Decimal] = {}
    for day, parts in pieces.items():
        kept = Fraction(0)
        for part, rate in parts:
            whole = min(part, left)
            left -= whole
            kept += whole * Fraction(clause.share)
            kept += (part - whole) * Fraction(rate or _ZERO)
        share = kept / sum(part for part, _ in parts)
        shares[day] = Decimal(share.numerator) / Decimal(share.denominator)
    return shares


def extraordinary_share(
    last_pay: Decimal,
    pay: MonthPay,
    payer: PublicPayer,
    rates: ExtraordinaryLeaveRates,
    year: int,
) -> tuple[Decimal, bool]:
    """Return the share of the pay an extraordinary leave keeps in ``year``.

    The ceiling of art. 42 c. 5-ter D.Lgs. 151/2001 holds the pay and the
    contributions of the administration: INPS circ. 28/2012 Tabella 1 gives
    for 2012 36,730.21 to the CPDEL and 36,611.92 to the CTPS, that is
    45,472.00 over 1.2380 and 1.2420, and a twelfth of it a month.

    Args:
        last_pay: The last monthly pay of fixed and continuous items.
        pay: The pay of the month.
        payer: The administration, with its pension rate.
        rates: The ceilings of the law.
        year: Year of the leave.

    Returns:
        The last pay with its share of the extra months, at most the ceiling,
        over the pay of the month; and whether the ceiling is known.
    """
    monthly = last_pay * (_MONTHS + pay.extra_months) / _MONTHS
    total = rates.yearly_total(year)
    if total is not None:
        monthly = min(monthly, total / (_ONE + payer.pension_rate) / _MONTHS)
    return monthly / pay.monthly, total is not None
