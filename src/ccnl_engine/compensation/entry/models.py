"""The entry pay of a CCNL: a new hire paid below the level for some months."""

from datetime import date
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.apprenticeship.models import UnderClassificationPeriod
from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["EntryPay", "TransitionHireBand"]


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
        suspended_from: First hire day the clause was suspended for (Logistica,
            craft section Art. 5: "per i contratti stipulati a far data dal 1°
            agosto 2023"); ``None`` when it never was.
        suspended_until: Last hire day of the suspension.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    periods: tuple[UnderClassificationPeriod, ...] = Field(min_length=1)
    excluded_levels: tuple[str, ...] = ()
    suspended_from: date | None = None
    suspended_until: date | None = None
    provenance: RuleProvenance | None = None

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
