"""Assurance of one ruleset: its identity and its readiness.

A payroll result reads rules from several rulesets: the CCNL, the tax and
INPS year files, the variable-pay and family-deduction rules and the surtax
tables.  :class:`RulesetAssurance` reports, for each of them, which file was
read (identity and integrity hash) and who checked its values.

Only CCNL rulesets carry a readiness tier.  The tax, INPS and surtax files
record provenance per rule and no tier, so their :attr:`RulesetAssurance\
.readiness` is ``None``: not tracked, never assumed.

A CCNL ruleset also reports what its payslips were compared with
(:class:`AssuranceAxes`): a real payslip or an official example, or the
output of another payroll program.  The tier says who read the values.

A CCNL ruleset also carries the date its next review is due.  The tier is a
property of the file; whether the review is overdue depends on the day a
run pays, so :meth:`RulesetAssurance.review_overdue` takes that day and the
assessment of the run applies it (see :mod:`~italian_payroll_engine.assurance.rules`).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

from italian_payroll_engine.provenance.ruleset.models import (
    RulesetIdentity,
    RulesetReadiness,
)

if TYPE_CHECKING:
    import datetime as dt

__all__ = ["AssuranceAxes", "RulesetAssurance", "RulesetKind"]


class RulesetKind(StrEnum):
    """Which part of the bundle a ruleset belongs to.

    The kind is set by the loader that read the ruleset, never inferred from
    its id.

    Attributes:
        CCNL: A collective agreement: salary tables, allowances, work rules.
        TAX: A tax year file: IRPEF, deductions, variable pay, family
            deductions.
        INPS: An INPS contribution year file.
        SURTAX: A regional or municipal surtax table.
    """

    CCNL = "ccnl"
    TAX = "tax"
    INPS = "inps"
    SURTAX = "surtax"


_VERIFIED = frozenset({RulesetReadiness.AI_VERIFIED, RulesetReadiness.HUMAN_VERIFIED})


@dataclass(frozen=True, slots=True)
class AssuranceAxes:
    """What the payslips of a CCNL ruleset were compared with.

    That the implementation is tested is a property of the release (the
    full suite runs on the commit that builds the bundle), not of one
    ruleset, so it is no axis here.

    Attributes:
        externally_compared: At least one ``verified`` reference case
            compares the engine with an output it did not produce (a
            payslip, an official worked example).
        program_compared: At least one case compares the engine with a
            payslip another payroll program generated on fictitious data.
            Weaker than ``externally_compared``: nobody was paid with it.
    """

    externally_compared: bool
    program_compared: bool


@dataclass(frozen=True, slots=True)
class RulesetAssurance:
    """Identity and readiness of one ruleset.

    Attributes:
        identity: Id, version, validity, source and integrity hash.
        kind: Part of the bundle the ruleset belongs to.
        readiness: Readiness tier set by a reviewer; ``None`` when the kind
            tracks no tier (every kind but :attr:`RulesetKind.CCNL`).
        review_due: Day by which the next review is due, the CCNL
            ``verification.review_due``; ``None`` when the ruleset records
            none (every kind but :attr:`RulesetKind.CCNL`).
        axes: What the payslips of a CCNL ruleset were compared with;
            ``None`` for every other kind.
    """

    identity: RulesetIdentity
    kind: RulesetKind
    readiness: RulesetReadiness | None
    review_due: dt.date | None = None
    axes: AssuranceAxes | None = None

    @classmethod
    def without_tier(
        cls, identity: RulesetIdentity, kind: RulesetKind
    ) -> RulesetAssurance:
        """Report a ruleset whose kind tracks no readiness tier.

        Returns:
            The assurance, with no readiness.
        """
        return cls(identity, kind, None)

    def __str__(self) -> str:
        """Collapse to the ``id@version`` of the identity.

        Returns:
            The identity as ``id@version``.
        """
        return str(self.identity)

    @property
    def id(self) -> str:
        """Stable id of the ruleset, e.g. ``ccnl/metalmeccanico-federmeccanica``."""
        return self.identity.id

    @property
    def source_hash(self) -> str:
        """sha256 of the data file the ruleset was read from."""
        return self.identity.source_hash

    @property
    def readiness_tracked(self) -> bool:
        """Whether the ruleset carries a readiness tier at all."""
        return self.readiness is not None

    @property
    def is_verified(self) -> bool:
        """Whether an AI model or a person checked every value of the ruleset."""
        return self.readiness in _VERIFIED

    def review_overdue(self, on: dt.date) -> bool:
        """Whether the next review was due before ``on``.

        The due day itself is still in time.  A ruleset that records no
        review date is never overdue.

        Args:
            on: Day the review date is compared with, e.g. the payment date
                of a run.

        Returns:
            ``True`` when :attr:`review_due` is set and earlier than ``on``.
        """
        return self.review_due is not None and self.review_due < on
