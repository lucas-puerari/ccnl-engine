"""The CCNL cap of a disciplinary fine, on top of the legal four hours.

Commercio caps the fines of the operatori di vendita (protocol arts. 7 and
22) at a share of one day of pay: 10% for an unjustified absence, half a day
for the other fines.  The day is the one an unjustified absence is deducted
at: the monthly pay of the hourly base over the days of the CCNL absence
rule (:mod:`~italian_payroll_engine.absence.policies`).  Where the worker is paid by
commission too, "per retribuzione si intende la media mensile dei guadagni
globali percepiti nei dodici mesi precedenti" (protocol art. 15): the day holds
the average commissions.  The 10% is read on one day of
pay whatever the days of the absence, up to three: the clause refers it to
"la retribuzione giornaliera di fatto", not to the sum withheld, and the
lower cap is the reading more favourable to the worker.  Terme caps every
fine at three hours of the hourly base (art. 62 II b).  Turismo has the three
hours too (art. 138 c. 1 c) and caps the fine for an unjustified absence at a
share of the pay the days lose (art. 139 c. 2).  Art. 138 c. 7 a) names those
absences among the cases of its own fine and art. 139 sets aside none of it: the
two caps hold together and the lower one stops the fine, the reading more
favourable to the worker.  Past the days of art. 139 the three hours hold alone.
Federmeccanica counts its three hours on the minimo tabellare alone (Titolo VII
art. 8 c).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.policies import verified_rules
from italian_payroll_engine.absence.unit.rules import DAILY_DIVISORS
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.personal_withholding.fine.absence.rules import absence_cap

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.personal_withholding.fine.absence.models import (
        AbsenceFineCap,
    )
    from italian_payroll_engine.personal_withholding.fine.inputs import (
        DisciplinaryFineEvent,
    )
    from italian_payroll_engine.personal_withholding.fine.models import FineCap
    from italian_payroll_engine.working_time.hourly.policies import (
        HourlyBase,
        HourlyTerms,
    )

__all__ = [
    "CcnlFineCap",
    "cap_amount",
    "cap_name",
    "ccnl_cap",
    "daily_pay",
    "lower_cap",
]


@dataclass(frozen=True, slots=True)
class CcnlFineCap:
    """The CCNL caps that concern one fine.

    Attributes:
        rule: The cap that applies to the fine.
        absence_rule: The lowest cap of a fine for an unjustified absence when
            the event does not say whether it is one, or of how many days; else
            ``None``.
        ceiling: The cap of every fine, which holds next to ``rule`` when that
            one is of the absence alone; else ``None``.
    """

    rule: FineCap
    absence_rule: FineCap | None = None
    ceiling: FineCap | None = None


def _absence_clause(terms: HourlyTerms) -> tuple[AbsenceFineCap, str] | None:
    work = None if terms.ccnl is None else terms.ccnl.work_rules
    clause = None if work is None else work.absence_fine_cap
    if clause is None or terms.level_code is None:
        return None
    return clause, terms.level_code


def ccnl_cap(event: DisciplinaryFineEvent, terms: HourlyTerms) -> CcnlFineCap | None:
    """Return the CCNL cap of the fine at the worker's level.

    Returns:
        The cap of the reason of the fine, the one of the other fines when
        the reason is not stated or has no cap of its own; for an absence of
        stated days the cap of its days with the one of every fine as the
        ceiling, or the latter alone past the last band; ``None`` when the
        CCNL caps no fine of the level.
    """
    work = None if terms.ccnl is None else terms.ccnl.work_rules
    caps = {
        cap.unjustified_absence: cap
        for cap in (() if work is None else work.fine_caps)
        if terms.level_code in cap.levels
        and (
            cap.category is None
            or (terms.category is not None and cap.category == terms.category.value)
        )
    }
    clause = _absence_clause(terms)
    lowest = None
    if clause is not None and event.unjustified_absence is not False:
        lowest = absence_cap(*clause, event.absence_days or 1)
    rule = caps.get(bool(event.unjustified_absence), caps.get(False))
    if event.absence_days is not None and lowest is not None:
        return CcnlFineCap(lowest, ceiling=rule)
    if rule is None:
        return None
    unstated = event.unjustified_absence is None
    return CcnlFineCap(rule, lowest or (caps.get(True) if unstated else None))


def daily_pay(
    event: DisciplinaryFineEvent, terms: HourlyTerms, base: HourlyBase
) -> Decimal | None:
    """Return one day of the full-time monthly pay of ``base``, unrounded.

    Returns:
        The monthly pay, with the average commissions of an operatore di
        vendita, over the days of the CCNL absence rule, at most the day of a
        part-time worker; ``None`` without a verified daily rule.
    """
    rules = verified_rules(terms, event.event_date)
    if isinstance(rules, str):
        return None
    days = DAILY_DIVISORS.get(rules.daily_divisor_method)
    return None if days is None else (base.monthly + terms.commission) / days


def _of_minimum(base: HourlyBase) -> HourlyBase:
    return base.without({code for code, _ in base.components} - {"base_salary"})


def cap_amount(
    cap: FineCap, event: DisciplinaryFineEvent, terms: HourlyTerms, base: HourlyBase
) -> Decimal | None:
    """Return the most the fine may reach under ``cap``, to the cent.

    Returns:
        The hours of the cap at the hourly base, or at its minimo alone, or
        the share of a day of pay; ``None`` for a share without a verified
        daily rule.
    """
    if cap.hours is not None:
        return money(cap.hours * (_of_minimum(base) if cap.of_minimum else base).rate)
    day = daily_pay(event, terms, base)
    return None if day is None else money((cap.daily_share or 0) * day)


def lower_cap(
    clause: CcnlFineCap,
    event: DisciplinaryFineEvent,
    terms: HourlyTerms,
    base: HourlyBase,
) -> tuple[FineCap, Decimal | None]:
    """Return the cap of ``clause`` that stops the fine first and its amount.

    Returns:
        The rule, or its ceiling when lower; the rule with ``None`` when its
        amount cannot be derived.
    """
    cap = cap_amount(clause.rule, event, terms, base)
    if cap is None or clause.ceiling is None:
        return clause.rule, cap
    ceiling = cap_amount(clause.ceiling, event, terms, base)
    if ceiling is None or cap <= ceiling:
        return clause.rule, cap
    return clause.ceiling, ceiling


def cap_name(cap: FineCap) -> str:
    """Return what ``cap`` measures, for a notice.

    Returns:
        The hours of pay, or the share of a day of pay.
    """
    if cap.hours is not None:
        return f"{cap.hours} hours of {'the minimo' if cap.of_minimum else 'pay'}"
    return f"{cap.daily_share:.0%} of a day of pay"
