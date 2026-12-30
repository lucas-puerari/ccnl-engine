"""The clause that keeps the hours the leave matured at."""

from __future__ import annotations

from decimal import Decimal  # noqa: TC003

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["PeriodHours"]


class PeriodHours(BaseModel):
    """The leave is paid at the hours of the months it matured in.

    Logistica art. 56 c. 22: when a worker passes from part time to full time
    or back, "nel relativo anno solare i ratei di retribuzione globale mensili
    relativi a tutti gli istituti contrattuali e legali sono calcolati in
    misura proporzionale all'effettiva durata della prestazione lavorativa nei
    due distinti periodi".

    Commercio art. 94 and its sister clauses: the ferie of "i lavoratori a
    tempo parziale" are paid at "la prestazione di lavoro ordinario riferita al
    periodo di maturazione delle ferie", with no limit to the year.

    Attributes:
        part_time_only: Whether the clause speaks of the part-time workers
            alone, and of the days of any year.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    part_time_only: bool = False
    provenance: RuleProvenance | None = None

    def floors(self, ratio: Decimal, *, own_year: bool) -> bool:
        """Return whether a contractual day permit keeps the current-rate floor.

        Ferie outside the clause keeps its statutory accrual ratio instead.

        Args:
            ratio: Part-time ratio in force on the day.
            own_year: Whether the days matured in the calendar year of the
                payment.

        Returns:
            For a clause on the part-time workers, whether the worker is now at
            full time; else whether the days are of an earlier year, out of
            the "relativo anno solare".
        """
        return ratio == 1 if self.part_time_only else not own_year
