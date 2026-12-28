"""The fiscal position of the worker a run reads: residence, family, income.

The request carries these facts one by one; the amounts of a run read them
as one group, so a step that needs the residence or the family takes the
position rather than four loose fields.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.family.inputs import FamilyComposition
    from ccnl_engine.irpef.other_income.inputs import CurrentYearTaxFacts

__all__ = ["FiscalPosition"]


@dataclass(frozen=True, slots=True)
class FiscalPosition:
    """Residence, family and income of the tax year of the worker.

    Attributes:
        regione: Region code of the domicilio fiscale, ``None`` when unknown.
        comune_belfiore: Belfiore code of the comune, ``None`` when unknown.
        family_composition: Dependents, ``None`` when the worker declared none.
        current_year: Income of the tax year beyond this employment, ``None``
            when the worker declared none.
    """

    regione: str | None = None
    comune_belfiore: str | None = None
    family_composition: FamilyComposition | None = None
    current_year: CurrentYearTaxFacts | None = None
