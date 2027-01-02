"""The entry pay of a CCNL and the passages to a higher level after some months."""

from datetime import date
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.apprenticeship.models import UnderClassificationPeriod
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["EntryPay", "LevelPassage", "TransitionHireBand"]


class TransitionHireBand(BaseModel):
    """Minimum hire date and level tenure for an entry-level promotion."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    hired_from: date
    after_months: int = Field(gt=0)


class EntryPay(BaseModel):
    """A permanent hire the employer may pay below the level for some months.

    Studi professionali Art. 56: the over 50 and the long-term unemployed
    hired "a tempo indeterminato" may be paid "un salario di ingresso pari
    alla retribuzione fino a due livelli immediatamente inferiori per i primi
    9 mesi dalla data di assunzione, e di un livello per i successivi 6 mesi".
    Logistica Art. 11 ter: a driver licensed for less than three years takes
    "90% della retribuzione tabellare" of the own level for two years; craft
    section Art. 5: a hire over 29 takes 85%, 90%, 90%, 95% and 95% in the
    first five years.

    Attributes:
        periods: Months from the hire and the levels below of each, in
            order; the last ends when the entry pay ends.  A ``percentage``
            pays that share of the minimo alone.
        excluded_levels: Levels the entry pay is not applicable to.
        comporto: Calendar sick days kept across the whole permanent reinsertion
            contract, summed over all episodes; ``None`` for no special limit.
        required_role: Assignment the employer must explicitly certify.
        suspended_from: First hire day the clause was suspended for (Logistica,
            craft section Art. 5: "per i contratti stipulati a far data dal 1°
            agosto 2023"); ``None`` when it never was.
        suspended_until: Last hire day of the suspension.
        clause: Name the caller gives the clause in
            ``Permanent.entry_pay_clause``; ``None`` where the CCNL has one
            clause only.
        alternative: The other clause of a CCNL with two for one worker, paid
            when the caller names it (Logistica, a craft firm that hires a
            driver: Art. 11 ter, and Art. 5 of the craft section).
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    periods: tuple[UnderClassificationPeriod, ...] = Field(min_length=1)
    excluded_levels: tuple[str, ...] = ()
    comporto: int | None = Field(default=None, ge=1)
    required_role: str | None = None
    suspended_from: date | None = None
    suspended_until: date | None = None
    clause: str | None = Field(default=None, min_length=1)
    alternative: "EntryPay | None" = None
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _check_alternative(self) -> Self:
        other = self.alternative
        if other is not None and (
            self.clause is None or other.clause in {None, self.clause}
        ):
            msg = "two entry pay clauses need a name each, and not the same one"
            raise ValueError(msg)
        return self

    def named(self, clause: str | None) -> "EntryPay | None":
        """Return the clause the caller names.

        Returns:
            This clause when none is named, ``None`` when the CCNL has no
            clause of that name.
        """
        if clause is None or clause == self.clause:
            return self
        other = self.alternative
        return other if other is not None and other.clause == clause else None

    @model_validator(mode="after")
    def _check_suspension(self) -> Self:
        first, last = self.suspended_from, self.suspended_until
        if (first is None) != (last is None):
            msg = "suspended_from and suspended_until go together"
            raise ValueError(msg)
        if first is not None and last is not None and last < first:
            msg = f"suspended_until ({last}) must not precede suspended_from ({first})"
            raise ValueError(msg)
        return self

    def suspended_on(self, hired_on: date) -> bool:
        """Return whether the clause was suspended for a hire of ``hired_on``.

        Returns:
            ``True`` from the first to the last day of the suspension.
        """
        first, last = self.suspended_from, self.suspended_until
        return first is not None and last is not None and first <= hired_on <= last


class RoleTransition(BaseModel):
    """Mandatory promotion for a stated job from a cutoff date.

    ``after_months`` counts complete months in the old level; zero means
    immediate promotion from ``from_day``. The caller states the role and,
    when months matter, the date the old level started. A passage with
    ``credited_service`` instead reads the certified career months through
    the last day of the preceding month. The agreement identifies the
    qualifying service for that count.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    to: str
    from_day: date
    until_day: date | None = None
    after_months: int = Field(default=0, ge=0)
    credited_service: bool = False
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _valid_dates(self) -> Self:
        if self.until_day is not None and self.until_day < self.from_day:
            msg = "role transition end precedes its start"
            raise ValueError(msg)
        return self


class LevelPassage(BaseModel):
    """A passage to a higher level the CCNL sets after some months at a level.

    The job or a company agreement may exclude it, so the level stays the
    caller's fact and the run only gives a notice (Federmeccanica, Title II
    art. 1: "i lavoratori inquadrati nel Livello D1 dopo 18 mesi di
    ininterrotta permanenza passeranno al Livello D2").  A passage the run
    applies by itself is ``Level.transition_to``.  A renewal may instead
    close a level from a day and move its workers up (Confapi, ipotesi of 26
    May 2021, art. 11: the first category).

    Attributes:
        to: Code of the level the worker passes to.
        category: Category the passage is of, ``None`` for all of them.
        after_months: Calendar months at the level before the passage,
            ``None`` for a level closed from a day.
        from_day: The day from which the level is closed, ``None`` for a
            passage after some months.
        subsectors: Employer sub-sectors whose classification has the
            passage; empty for all of them.
        condition: What the passage asks beside the months and the engine
            does not know, as it completes "it is of the workers ...".
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    to: str
    category: WorkerCategory | None = None
    after_months: int | None = Field(default=None, gt=0)
    from_day: date | None = None
    subsectors: tuple[str, ...] = ()
    condition: str | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_time(self) -> Self:
        if (self.after_months is None) == (self.from_day is None):
            msg = "a passage is after some months or from a day"
            raise ValueError(msg)
        return self
