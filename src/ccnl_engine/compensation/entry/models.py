"""The entry pay of a CCNL and the passages to a higher level after some months."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.apprenticeship.models import UnderClassificationPeriod
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.provenance.source.rule.models import RuleProvenance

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

    Attributes:
        periods: Months from the hire and the levels below of each, in
            order; the last ends when the entry pay ends.
        excluded_levels: Levels the entry pay is not applicable to.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    periods: tuple[UnderClassificationPeriod, ...] = Field(min_length=1)
    excluded_levels: tuple[str, ...] = ()
    provenance: RuleProvenance | None = None


class LevelPassage(BaseModel):
    """A passage to a higher level the CCNL sets after some months at a level.

    The job or a company agreement may exclude it, so the level stays the
    caller's fact and the run only gives a notice (Federmeccanica, Title II
    art. 1: "i lavoratori inquadrati nel Livello D1 dopo 18 mesi di
    ininterrotta permanenza passeranno al Livello D2").  A passage the run
    applies by itself is ``Level.transition_to``.

    Attributes:
        to: Code of the level the worker passes to.
        category: Category the passage is of, ``None`` for all of them.
        after_months: Calendar months at the level before the passage.
        condition: What the passage asks beside the months and the engine
            does not know, as it completes "it is of the workers ...".
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    to: str
    category: WorkerCategory | None = None
    after_months: int = Field(gt=0)
    condition: str | None = None
    provenance: RuleProvenance
