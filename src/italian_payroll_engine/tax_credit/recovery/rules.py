"""What a conguaglio puts off of the credits of L. 207/2024 found not due.

Art. 1 c. 7: above 60 EUR "il recupero dello stesso è effettuato in dieci rate
di pari ammontare".  AdE circ. 4/E/2025 par. 1.2 sets the somma esente (c. 4) and
the ulteriore detrazione (c. 6) against each other first: a somma not due
because the deduction is, is recovered for "un ammontare pari all'importo erogato
al netto dell'ulteriore detrazione fiscale spettante" (p. 17); of a deduction not
due because the income fell to 20,000 EUR or less, the agent pays the somma
"effettuando la compensazione tra le somme a debito e quelle a credito", and puts
in ten installments "l'importo erogato, al netto di quanto effettivamente
spettante", when above 60 EUR (p. 18).  The 60 EUR are of the two together:
"anche complessivamente considerato" (p. 17).

The trattamento integrativo has a rule of its own (D.L. 3/2020 art. 1 c. 3).
"""

from __future__ import annotations

from decimal import ROUND_DOWN, Decimal

from italian_payroll_engine.balance.obligation.models import RECOVERY_RULES
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan

__all__ = ["SINGLE_RECOVERY_LIMIT", "open_plan"]

_ZERO = Decimal(0)
#: L. 207/2024 art. 1 c. 7: up to 60 EUR the excess is recovered in full.
SINGLE_RECOVERY_LIMIT = Decimal(60)
#: Below it ten equal installments of whole cents cannot make the amount.
_SMALLEST_PLAN = Decimal(1)
_CENT = Decimal("0.01")


def _within(amount: Decimal, limit: Decimal, installments: int) -> Decimal:
    """Return the amount whose installments after the first fit in ``limit``.

    Returns:
        ``amount``, or the highest one that leaves at most ``limit`` after its
        first installment.
    """
    highest = max(limit, _ZERO).quantize(_CENT, ROUND_DOWN) * installments
    return min(amount, (highest / (installments - 1)).quantize(_CENT, ROUND_DOWN))


def open_plan(
    kind: str, excess: Decimal, other: Decimal, *, limit: Decimal | None = None
) -> RecoveryPlan | None:
    """Return the installments a conguaglio opens on an ``excess``, if any.

    Args:
        kind: The credit found not due.
        excess: What the worker had of it above the annual due.
        other: Balance of the other credit of the law on the same run: positive
            when still to give, set against ``excess``; negative when not due
            either, which counts for the 60 EUR alone.
        limit: Highest amount the run may put off, ``None`` without one.

    Returns:
        The plan before its first installment, or ``None`` when the run recovers
        the whole excess.
    """
    if excess - other <= SINGLE_RECOVERY_LIMIT:
        return None
    count = RECOVERY_RULES[kind].installments
    amount = excess - max(other, _ZERO)
    if limit is not None:
        amount = _within(amount, limit, count)
    if amount < _SMALLEST_PLAN:
        return None
    return RecoveryPlan.create(kind, amount, count)
