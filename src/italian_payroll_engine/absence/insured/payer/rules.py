"""Who pays the INAIL indemnity of a work injury: the employer first, or INAIL."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.injury.integration.rules import tops_up
from italian_payroll_engine.employer.option.models import (
    INAIL_ADVANCE,
    INAIL_ADVANCE_AUTHORISED,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.absence.insured.models import InjuryRules
    from italian_payroll_engine.absence.insured.rules import InsuredPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms

__all__ = [
    "advance_line",
    "advanced_amount",
    "advanced_part",
    "employer_advances",
    "payer_inputs",
]

_ZERO = Decimal(0)
_ONE = Decimal(1)


def employer_advances(
    rules: InjuryRules | None, terms: InsuredTerms, injury_on: date
) -> bool:
    """Return whether the employer advances the INAIL indemnity, or part of it.

    Returns:
        What the CCNL says for the contract of the worker, ``False`` without
        a clause, for an injury before the clause or without a required
        employer authorisation.
    """
    if rules is None or not rules.advanced:
        return False
    if rules.advanced_from is not None and injury_on < rules.advanced_from:
        return False
    if rules.requires_advance_authorisation and (
        terms.employer is None
        or terms.employer.options.get(INAIL_ADVANCE) != INAIL_ADVANCE_AUTHORISED
    ):
        return False
    return terms.permanent or not rules.advanced_permanent_only


def _reached(rules: InjuryRules, injury_on: date, day: date) -> bool:
    return rules.advanced_to_recovery or tops_up(rules, injury_on, day)


def _share(rules: InjuryRules, injury_on: date, day: date) -> Decimal:
    if not _reached(rules, injury_on, day):
        return _ZERO
    after = (day - injury_on).days
    held = [s.share for s in rules.advanced_shares if s.day_from <= after]
    return held[-1] if held else _ONE


def advanced_part(
    rules: InjuryRules | None, injury_on: date, shares: Mapping[date, Decimal]
) -> Decimal | None:
    """Return the part of the INAIL pay the CCNL has the employer advance.

    The advance is of the whole, or of the share the clause names for the day.
    It ends with the treatment of the CCNL, unless a clause carries it on: past
    its last band INAIL pays the worker.

    Args:
        rules: The CCNL treatment, ``None`` for the statutory one.
        injury_on: Day of the injury.
        shares: What INAIL pays for each day.

    Returns:
        The sum rounded to cents, ``None`` when it is the whole indemnity.
    """
    if rules is None:
        return None
    held = {day: _share(rules, injury_on, day) for day in shares}
    if all(share == _ONE for share in held.values()):
        return None
    return money(sum((shares[day] * share for day, share in held.items()), _ZERO))


def advanced_amount(pay: InsuredPay, *, advanced: bool) -> Decimal:
    """Return what the employer pays of the insurer's indemnity in the run.

    Returns:
        Zero when the insurer pays the worker, else the part the CCNL has
        advanced, or the whole.
    """
    if not advanced:
        return _ZERO
    return pay.indemnity if pay.advanced_part is None else pay.advanced_part


def advance_line(
    rules: InjuryRules | None,
    injury_on: date,
    last: date,
    pay: InsuredPay,
    *,
    advanced: bool,
) -> tuple[str, Decimal, str, Decimal]:
    """Return the payslip line of the advance, for ``post_lines``.

    Args:
        rules: The CCNL treatment, ``None`` for the statutory one.
        injury_on: Day of the injury.
        last: Last day of the injury in the run.
        pay: The pay of the run, whose last days are INAIL's.
        advanced: Whether the employer advances the indemnity.

    Returns:
        The amount and the days it is of, those the advance reaches.
    """
    paid = (last - timedelta(days=n) for n in range(pay.days))
    days = sum(rules is None or _reached(rules, injury_on, day) for day in paid)
    amount = advanced_amount(pay, advanced=advanced)
    code = "inail" if rules is None else rules.insurer_code
    return code, amount, "work_injury_item", Decimal(days)


def payer_inputs(pay: InsuredPay, *, advanced: bool) -> dict[str, str | Decimal]:
    """Return who pays the indemnity, for the decision of the run.

    Returns:
        ``indemnity_advanced``; with a part advanced, its amount and the one
        the insurer pays the worker, which the payslip does not hold.
    """
    inputs: dict[str, str | Decimal] = {
        "indemnity_advanced": "yes" if advanced and pay.advanced_part != 0 else "no"
    }
    if advanced and pay.advanced_part:
        inputs["indemnity_advanced_amount"] = pay.advanced_part
        inputs["indemnity_paid_by_insurer"] = pay.indemnity - pay.advanced_part
    return inputs
