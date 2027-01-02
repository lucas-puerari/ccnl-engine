"""Rejection of an event value the caller left out and the engine cannot derive."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, NoReturn

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError

if TYPE_CHECKING:
    from datetime import date

__all__ = ["Unstated", "reject_underived"]


@dataclass(frozen=True)
class Unstated:
    """Why a value is not derived: an input (``field``) left out, and why."""

    field: str
    reason: str


def reject_underived(
    field: str | None,
    feature: str,
    day: date,
    reason: str | Unstated,
    alternative: str | None = None,
) -> NoReturn:
    """Reject an event value the caller left out and the engine cannot derive.

    Args:
        field: The value left out, or ``None`` if only a rule is missing.
        feature: The feature that needs it.
        day: Day of the event.
        reason: Why the engine does not derive it.
        alternative: What else the caller can state when the rule is missing.

    Raises:
        InvalidInputError: When ``reason`` is :class:`Unstated`, naming it.
        MissingRuleError: Otherwise: the rule is missing, and passing the
            value is the workaround its remediation names.
    """
    if isinstance(reason, Unstated):
        msg = f"{field} on {day} is not stated and {reason.reason}"
        remedy = f"Pass {reason.field}, or {field}."
        raise InvalidInputError(
            msg, field=reason.field, feature=feature, remediation=remedy
        )
    if field is None:
        raise MissingRuleError(
            reason, as_of=day, feature=feature, remediation=alternative
        )
    msg = f"{reason}, and {field} is not stated"
    raise MissingRuleError(
        msg,
        as_of=day,
        feature=feature,
        remediation=" ".join(
            filter(
                None,
                (f"Pass {field}: the engine does not derive it here.", alternative),
            )
        ),
    )
