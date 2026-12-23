"""Maternity indemnity base from the preceding month, and what offsets it."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.sickness.base.inputs import InpsSicknessBase
from ccnl_engine.sickness.base.normal.rules import counted_share
from ccnl_engine.sickness.base.rules import daily_base

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.models import MaternityRules
    from ccnl_engine.absence.insured.rules import MonthPay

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
    (:func:`~ccnl_engine.sickness.base.rules.daily_base`).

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


def maternity_offset(
    insurer: Decimal,
    rules: MaternityRules,
    pay: MonthPay,
    base_pay: InpsSicknessBase | None,
    rmgg: Decimal | None,
) -> Decimal:
    """Return the INPS share of a leave as set against the top-up.

    Without a stated base the run's daily base holds the ratei of the extra
    months beside a thirtieth of the monthly pay: they are not counted.

    Returns:
        The share the CCNL counts, grossed up on a net basis.
    """
    counted = _ONE
    if rules.normal_pay_indemnity:
        counted = counted_share(pay.chain, base_pay, rmgg)
        if rmgg is None:
            counted = counted * _MONTHS / (_MONTHS + pay.extra_months)
    return pay.grossed(insurer * counted, net_basis=rules.net_basis)
