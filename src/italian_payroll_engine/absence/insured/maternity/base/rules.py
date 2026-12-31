"""Maternity indemnity base from the preceding month, and what offsets it."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.base.normal.rules import counted_share
from italian_payroll_engine.sickness.base.rules import daily_base, share_divisor

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import MaternityRules
    from italian_payroll_engine.absence.insured.rules import MonthPay

_ONE = Decimal(1)
_MONTHS = 12


def maternity_daily_base(
    base: InpsSicknessBase | None,
    category: WorkerCategory | None,
    monthly_payments: Decimal | None,
) -> tuple[Decimal | None, bool]:
    """Return the maternity daily base and whether the engine can compute one.

    Art. 23 D.Lgs. 151/2001 pays the leave on the pay of the month before,
    and INPS computes it as the sickness base: "la retribuzione media
    globale giornaliera da prendere a base per il calcolo dell'indennità
    giornaliera di maternità ... è identica a quella da prendere a base per
    il calcolo dell'indennità giornaliera di malattia" (INPS circ. 10/1980
    par. 2.4).  An impiegata's pay over 30 (or over the days worked or paid
    of a month not worked in full), an operaia's over the days worked or
    paid, the monthly share of the extra months over 30 or 25
    (:func:`~italian_payroll_engine.sickness.base.rules.daily_base`).

    Returns:
        ``(rmgg, computable)``: the base, ``None`` when the stated pay does
        not give one (an operaia without her days, a month not worked in
        full without the pay of a whole month) or no pay is stated; whether
        the engine can compute a base once the pay is stated.
    """
    computable = category is not None and monthly_payments is not None
    if not computable or base is None or monthly_payments is None:
        return None, computable
    return daily_base(base, category, monthly_payments), True


def ratei_share(
    base: InpsSicknessBase | None,
    category: WorkerCategory | None,
    extra_months: Decimal,
    rmgg: Decimal | None,
) -> Decimal:
    """Return the share of the INPS indemnity for the ratei of the extra months.

    Args:
        base: The stated pay of the month before the leave.
        category: Category of the worker, which divides the ratei.
        extra_months: Months the CCNL pays beyond the twelve.
        rmgg: The daily base of ``base``; ``None`` when the run pays on its
            own monthly pay.

    Returns:
        The daily ratei over the daily base; zero when INPS pays the worker.
    """
    if base is None or rmgg is None:
        return extra_months / (_MONTHS + extra_months)
    if not rmgg:
        return Decimal(0)
    whole = base.theoretical_pay if base.full_month_pay is None else base.full_month_pay
    return whole * extra_months / _MONTHS / share_divisor(category) / rmgg


def maternity_offset(
    insurer: Decimal,
    rules: MaternityRules,
    pay: MonthPay,
    base_pay: InpsSicknessBase | None,
    rmgg: Decimal | None,
    withheld: Decimal = Decimal(0),
) -> Decimal:
    """Return the INPS share of a leave as set against the top-up.

    Without a stated base the run's daily base holds the ratei of the extra
    months beside a thirtieth of the monthly pay: they are not counted.

    ``withheld`` is the share of the indemnity the run of the extra months
    withholds: it stays with the worker until then.

    Returns:
        The share the CCNL counts, grossed up on a net basis.
    """
    counted = _ONE - withheld
    if rules.normal_pay_indemnity:
        counted = counted_share(pay.chain, base_pay, rmgg)
        if rmgg is None:
            counted = counted * _MONTHS / (_MONTHS + pay.extra_months)
    return pay.grossed(insurer * counted, net_basis=rules.net_basis)
