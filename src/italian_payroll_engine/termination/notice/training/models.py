"""The days a resignation notice gains after training the employer gave."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.employment.category.models import WorkerCategory

__all__ = ["TrainingExtension"]


class TrainingExtension(BaseModel):
    """The notice a resignation adds after the training of a level.

    CED art. 194: "Nel caso pertanto in cui il lavoratore abbia fruito nei
    36 mesi precedenti la comunicazione di dimissione [...] di un intervento
    formativo [...] il lavoratore stesso è tenuto ad una prestazione
    aggiuntiva del preavviso"; Chimica PMI art. 62 (2026): "i termini di
    preavviso sono incrementati di n. 1 mese".

    Attributes:
        levels: The levels it applies to.
        categories: The categories it applies to (Tessile PMI art. 12: at
            the second level the impiegati alone); empty for any.
        roles: The roles of the worker (``Employment.roles``) it applies to,
            one of them (Informatica PMI art. 74: a training "certificato");
            empty for any.  It comes before the extension of every worker.
        more_than_hours: The hours of training it needs more than (0 for
            any training; CED: up to 16 hours, then beyond 16).
        up_to_months: The longest service in months it covers, inclusive;
            ``None`` for any longer one.
        months: The months added to the notice.
        days: The calendar days added to the notice.
        acts_from: The first day a resignation must be presented on for
            the extension to apply (Chimica PMI: the renewal of 23 February
            2026); ``None`` for any day.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    categories: tuple[WorkerCategory, ...] = ()
    roles: tuple[str, ...] = ()
    more_than_hours: Decimal = Field(default=Decimal(0), ge=0)
    up_to_months: int | None = Field(default=None, ge=0)
    months: int = Field(default=0, ge=0)
    days: int = Field(default=0, ge=0)
    acts_from: date | None = None

    def concerns(
        self,
        level: str,
        category: WorkerCategory | None,
        roles: frozenset[str] = frozenset(),
    ) -> bool:
        """Return whether it is for ``level``, ``category`` and ``roles``.

        Returns:
            ``True`` for one of its levels and, where it names categories or
            roles, one of them (an unknown one is none of them).
        """
        return (
            level in self.levels
            and (not self.categories or category in self.categories)
            and (not self.roles or not roles.isdisjoint(self.roles))
        )
