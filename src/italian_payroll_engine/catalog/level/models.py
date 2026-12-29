"""One level of a CCNL as the catalog lists it."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.employment.category.models import WorkerCategory

__all__ = ["LevelSummary"]


@dataclass(frozen=True, slots=True)
class LevelSummary:
    """One level of a bundled CCNL, as ``Employment.level_code`` names it.

    Attributes:
        code: The level code (e.g. ``"C3"``).
        description: Label of the level in the CCNL data.
        category: Worker category the level is restricted to, ``None``
            when the level admits any.
        valid_until: First day the level no longer exists, exclusive: a run
            whose competence month starts on or after it rejects the level
            and the worker's level must be restated.  ``None`` for a level
            still in force.
        apprenticeship_tracks: Names of the apprenticeship tracks that lead
            to the level, the ``Apprentice.track`` a run may state.
        ladder: Career ladder of its own the level sits on (the operatori
            di vendita), ``None`` for the ordinary levels.
        named_tracks: The tracks of :attr:`apprenticeship_tracks` a run
            follows only when ``Apprentice.track`` names them: never chosen
            on their own, even when they are the only track of the level,
            because they depend on a fact of the worker the run does not
            know.
    """

    code: str
    description: str
    category: WorkerCategory | None
    valid_until: date | None
    apprenticeship_tracks: tuple[str, ...] = ()
    ladder: str | None = None
    named_tracks: tuple[str, ...] = ()
