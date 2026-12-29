"""Calculation status, issues and decisions attached to payroll results.

A result is only as trustworthy as its weakest input.  Each capability that
cannot fully decide (an unknown table, a missing fact, an unsupported case)
records a :class:`CalculationIssue`; the calculation axis of the result
assurance is the worst status implied by its issues and decisions.  A
:class:`CalculationDecision` records what one capability actually decided,
from which normalized inputs and under which rule version.  Its
:class:`DecisionOrigin` tells a rule the engine applied from the bundle or
the law from a value the caller supplied in its place.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.fact.models import PUBLIC_FACTS
from italian_payroll_engine.limitation.types import ALL_TOTALS, ResultTotal
from italian_payroll_engine.types import FrozenDict

if TYPE_CHECKING:
    from collections.abc import Iterable
    from decimal import Decimal

    from italian_payroll_engine.provenance.source.models import SourceLocation

__all__ = [
    "CalculationDecision",
    "CalculationIssue",
    "CalculationStatus",
    "DecisionOrigin",
    "IssueCause",
]

_CODE_PATTERN = re.compile(r"[a-z][a-z0-9_]*")


class CalculationStatus(StrEnum):
    """How far the calculation of a result can be relied upon.

    It is the ``calculation`` axis of
    :class:`~italian_payroll_engine.assurance.models.ResultAssurance`; whether
    the amounts can be paid is the assurance payability, not this status.

    Members are listed from least to most severe.  Compare them with
    :attr:`severity` or combine them with :meth:`worst`; the string values
    do not sort in severity order.

    Attributes:
        FINAL: Every capability decided from known rules and facts.
        PROVISIONAL: Computed, but at least one decision rests on an
            assumption that may change the amounts once confirmed.
        INCOMPLETE: At least one amount could not be determined.
        REJECTED: The inputs cannot produce a meaningful result.
    """

    FINAL = "final"
    PROVISIONAL = "provisional"
    INCOMPLETE = "incomplete"
    REJECTED = "rejected"

    @property
    def severity(self) -> int:
        """Rank of this status, ``0`` for final up to ``3`` for rejected."""
        return _SEVERITY[self]

    @classmethod
    def worst(cls, statuses: Iterable[CalculationStatus]) -> CalculationStatus:
        """Return the most severe status in ``statuses``.

        Args:
            statuses: Statuses to combine, possibly empty.

        Returns:
            The status with the highest :attr:`severity`, or
            :attr:`FINAL` when ``statuses`` is empty.
        """
        return max(statuses, key=_SEVERITY.__getitem__, default=cls.FINAL)


class DecisionOrigin(StrEnum):
    """Where the rule behind a decision comes from.

    Attributes:
        ENGINE: The engine applied a rule of the bundled data or of the law.
        CALLER_SUPPLIED: The caller supplied a value (a rate, a multiplier,
            an amount) that stands in for a rule the engine would otherwise
            apply; no bundled source backs it.
    """

    ENGINE = "engine"
    CALLER_SUPPLIED = "caller_supplied"


_SEVERITY: dict[CalculationStatus, int] = {
    status: rank for rank, status in enumerate(CalculationStatus)
}
#: Highest severity of a notice, an issue that does not block.
_NOTICE_SEVERITY = _SEVERITY[CalculationStatus.PROVISIONAL]


class IssueCause(StrEnum):
    """What resolves a :class:`CalculationIssue`.

    Attributes:
        FACT: A fact of the request is missing: the caller supplies it.
        RULE: The bundle or the engine lacks the rule or the data the
            amount needs: it is added to the engine, and until then the
            amount is computed outside it.
        CONDITION: Anything else the message explains: an assumption, a
            figure the caller gave that differs from the rule, an amount
            left to a later run, an input whose absence another blocker
            already reports.
    """

    FACT = "fact"
    RULE = "rule"
    CONDITION = "condition"


def _require_code(value: str, name: str) -> None:
    if not _CODE_PATTERN.fullmatch(value):
        msg = f"{name} must be lower snake case (e.g. 'unknown_table'); got {value!r}"
        raise ValueError(msg)


def _require_text(value: str, name: str) -> None:
    if not value:
        msg = f"{name} must not be empty"
        raise ValueError(msg)


@dataclass(frozen=True, slots=True)
class CalculationIssue:
    """A condition that lowers the status of a calculation result.

    Attributes:
        code: Stable machine-readable identifier in lower snake case, e.g.
            ``"surtax_table_unknown"``.  Callers may branch on it.
        message: Human-readable explanation for the caller.
        status: Status the issue implies for the result that carries it.
        source: Normative source behind the issue, when one applies.
        fact: Name of the public input field whose absence raised the
            issue, e.g. ``"employment_income"``; one of
            :data:`PUBLIC_FACTS`, ``None`` when the issue is not about a
            missing fact.
        capability: Capability whose amounts the issue concerns, e.g.
            ``"seniority"``; ``None`` for a condition of the whole run (the
            opening state, the provenance of the rules).  The assessment
            reports one blocker per cause of a capability.
        cause: What resolves the issue: :attr:`IssueCause.FACT` whenever
            ``fact`` is set (a cause given with it stands for the case
            without a fact, and is replaced); without ``fact`` required and
            one of :attr:`IssueCause.RULE` and :attr:`IssueCause.CONDITION`.
        blocks: Whether the issue is a blocker of the result.  ``False``
            makes it a notice: the result records it and its status, and
            stays payable on its account (an unstated work province of a
            CCNL whose territorial tables cover some provinces only: an
            omission the caller can see, not one that stops the payroll).
            A notice is at most provisional.
        totals: The totals of the result the issue leaves unreliable: both
            unless the amount it concerns sits in one only (the INAIL
            premium, an employer cost, leaves the net pay alone).

    Raises:
        ValueError: When ``code`` is not lower snake case, ``fact`` is not
            one of :data:`PUBLIC_FACTS`, ``message`` is empty, an issue
            without ``fact`` has no ``cause`` or the cause ``fact``, a
            notice is incomplete or rejected, or ``totals`` is empty.
    """

    code: str
    message: str
    status: CalculationStatus
    source: SourceLocation | None = None
    fact: str | None = None
    capability: str | None = None
    cause: IssueCause | None = None
    blocks: bool = True
    totals: frozenset[ResultTotal] = ALL_TOTALS

    def __post_init__(self) -> None:  # noqa: D105
        _require_code(self.code, "code")
        _require_text(self.message, "message")
        if not self.totals:
            msg = f"issue {self.code!r} must leave at least one total unreliable"
            raise ValueError(msg)
        if not self.blocks and self.status.severity > _NOTICE_SEVERITY:
            msg = f"notice {self.code!r} must be final or provisional"
            raise ValueError(msg)
        if self.fact is not None:
            if self.fact not in PUBLIC_FACTS:
                msg = f"fact must be one of {sorted(PUBLIC_FACTS)}; got {self.fact!r}"
                raise ValueError(msg)
            object.__setattr__(self, "cause", IssueCause.FACT)
        elif self.cause is None or self.cause is IssueCause.FACT:
            msg = (
                f"issue {self.code!r} names no fact: its cause must be "
                "IssueCause.RULE or IssueCause.CONDITION"
            )
            raise ValueError(msg)


@dataclass(frozen=True, slots=True)
class CalculationDecision:
    """What one capability decided in a calculation, and why.

    Attributes:
        capability: Catalog feature name, e.g. ``"regional_surtax"``.
        status: Status implied by this decision.
        reason_code: Stable machine-readable reason in lower snake case,
            e.g. ``"table_found"``.
        rule: Identifier of the rule applied.
        rule_version: Version of the rule applied, e.g. the tax year or
            the data bundle version.
        inputs: Normalized inputs the decision was taken from.  Copied and
            read-only after construction.
        source: Normative source of the rule, when recorded.
        amount: Amount produced by the decision; ``None`` when the decision
            yields no amount or the amount is unknown.
        origin: Whether the engine applied the rule or the caller supplied
            it.  A caller-supplied decision cites no source.

    Raises:
        ValueError: When ``reason_code`` is not lower snake case, when
            ``capability``, ``rule`` or ``rule_version`` is empty, when
            ``amount`` is not finite, or when a caller-supplied decision
            cites a source.
    """

    capability: str
    status: CalculationStatus
    reason_code: str
    rule: str
    rule_version: str
    inputs: Mapping[str, Decimal | str] = field(default_factory=lambda: FrozenDict({}))
    source: SourceLocation | None = None
    amount: Decimal | None = None
    origin: DecisionOrigin = DecisionOrigin.ENGINE

    def __post_init__(self) -> None:  # noqa: D105
        _require_text(self.capability, "capability")
        _require_code(self.reason_code, "reason_code")
        _require_text(self.rule, "rule")
        _require_text(self.rule_version, "rule_version")
        if self.amount is not None and not self.amount.is_finite():
            msg = f"amount must be finite; got {self.amount}"
            raise ValueError(msg)
        if self.origin is DecisionOrigin.CALLER_SUPPLIED and self.source is not None:
            msg = "a caller-supplied decision cannot cite a source"
            raise ValueError(msg)
        object.__setattr__(self, "inputs", FrozenDict(dict(self.inputs)))
