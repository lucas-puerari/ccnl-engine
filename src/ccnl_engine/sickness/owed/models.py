"""What a CCNL leaves out of its sick pay: some elements, a missed check.

Edilizia ANCE art. 66: "da calcolarsi sugli elementi di cui ai numeri dall'1
al 10 dell'art. 44"; art. 98: the worker out at the medical check without a
reason "decade dal diritto al trattamento economico dovuto dall'impresa [...]
per l'intero per i primi 10 giorni e nella misura della metà per l'ulteriore
periodo, esclusi quelli di ricovero ospedaliero o già accertati da precedente
visita di controllo".
"""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["OwedSickPay"]


class OwedSickPay(BaseModel):
    """The part of the pay the treatment is measured on, and when it is lost.

    Attributes:
        excluded: Codes of the monthly elements the treatment leaves out.
        missed_check_days: First days of the illness wholly lost after a
            missed check (``SicknessEpisode.missed_check_on``); ``None`` when
            the CCNL has no such clause.
        missed_check_share: Share of the employer's pay lost on the later days.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    excluded: tuple[str, ...] = ()
    missed_check_days: int | None = Field(default=None, ge=1)
    missed_check_share: Decimal = Field(default=Decimal("0.5"), ge=0, le=1)
