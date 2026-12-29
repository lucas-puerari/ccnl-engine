"""The percentages a CCNL pays on the hours worked in conditions of hardship.

CCNL edilizia industria Art. 20: "Agli operai che lavorano nelle condizioni
di disagio in appresso elencate vanno corrisposte, in aggiunta alla
retribuzione, le indennità percentuali sottoindicate da computarsi sugli
elementi della retribuzione di cui al punto 3) dell'art. 24", each with a
national column and one for the provinces "in situazione extra"; "la
maggiore assorbe la minore", the rain or snow excepted, "soltanto per il
tempo di effettiva prestazione d'opera".
"""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["HardshipAllowances", "HardshipItem"]

_ZERO = Decimal(0)


class HardshipItem(BaseModel):
    """One condition of hardship and its percentage.

    Attributes:
        code: Code the caller names in ``HardshipWorkEvent.conditions``.
        description: Name and article of the condition.
        rate: Share of the hourly base of the national column; ``None`` when
            the territorial organisations set it (Art. 20 B: the gallerie,
            "entro i valori massimi"), the event then states it.
        extra_rate: Share in the provinces of ``extra_provinces``; ``None``
            when the same as ``rate``.
        local_cap: Highest share a territorially set rate may take; ``None``
            when the CCNL states none (Art. 23: alta montagna).
        cumulative: Whether the share adds to the highest of the others
            instead of being absorbed by it (Art. 20: "eccezione fatta per
            quella relativa alla pioggia o neve").
        tfr_relevant: Whether the amount enters the TFR base (Art. 33: the
            lettere B, C and D and the alta montagna, not the lavori vari).
        dive_day: Whether the share is paid on a day of dives, whole or half
            by their duration (Art. 20 D: the palombari).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    description: str
    rate: Decimal | None = Field(default=None, gt=_ZERO, le=Decimal(2))
    extra_rate: Decimal | None = Field(default=None, gt=_ZERO, le=Decimal(2))
    local_cap: Decimal | None = Field(default=None, gt=_ZERO, le=Decimal(2))
    cumulative: bool = False
    tfr_relevant: bool = False
    dive_day: bool = False

    @model_validator(mode="after")
    def _check_columns(self) -> Self:
        if self.rate is None and self.extra_rate is not None:
            msg = f"hardship {self.code}: an extra column needs the national one"
            raise ValueError(msg)
        if self.rate is not None and self.local_cap is not None:
            msg = f"hardship {self.code}: a cap is of a territorially set rate"
            raise ValueError(msg)
        return self


class HardshipAllowances(BaseModel):
    """The hardship percentages of a CCNL, on the hourly elements it names.

    Attributes:
        items: The conditions, each with its percentage.
        base_allowances: Codes of the allowances that join the base salary
            in the hourly base (Art. 24 point 3: the ex contingenza and the
            indennità territoriale di settore; not the EDR nor the
            maggiorazione of the caposquadra, of point 4 only).
        include_individual: Whether the individual elements of the worker
            join it (point 2: the "paga base di fatto", "minimo contrattuale
            più eventuale superminimo").
        extra_provinces: ISO 3166-2:IT codes of the provinces paid the extra
            column.
        day_hours: Hours of a whole day of dives (Art. 20 D: "mezza
            giornata, pari a quattro ore").
        dive_hours: Total hours of dives from which the whole day is paid.
        provenance: Source of the clause.
        tfr_provenance: Source of the items that enter the TFR base.

    Raises:
        ValueError: When two items share a code.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    items: tuple[HardshipItem, ...]
    base_allowances: tuple[str, ...] = ()
    include_individual: bool = False
    extra_provinces: frozenset[str] = frozenset()
    day_hours: Decimal = Field(default=Decimal(8), gt=_ZERO)
    dive_hours: Decimal = Field(default=Decimal("1.5"), gt=_ZERO)
    provenance: RuleProvenance
    tfr_provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _check_codes(self) -> Self:
        codes = [item.code for item in self.items]
        if len(set(codes)) != len(codes):
            msg = f"hardship items repeat a code: {codes}"
            raise ValueError(msg)
        return self

    def item(self, code: str) -> HardshipItem | None:
        """Return the item of ``code``.

        Returns:
            The item, ``None`` when the CCNL has none of that code.
        """
        return next((i for i in self.items if i.code == code), None)
