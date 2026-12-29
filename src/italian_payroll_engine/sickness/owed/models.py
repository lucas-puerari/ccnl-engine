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
        excluded_after_days: Days of the illness that still count them (Confapi
            art. 7 XI a: the 30% of the line workers for ten days).
        missed_check_days: First days of the illness wholly lost after a
            missed check (``SicknessEpisode.missed_check_on``); ``None`` when
            the CCNL has no such clause.
        missed_check_until_end: Lose employer pay from the missed check day to
            the end of the absence, in place of the first-days rule.
        missed_check_share: Share of the employer's pay lost on the later days.
        wage_guarantee: Whether an illness in a cassa integrazione that reduces
            the hours is topped up to the net pay of that cassa integrazione
            (``SicknessEpisode.wage_guarantee_net``; Confapi art. 25).
        wage_guarantee_share: Share of the percentages of the sick pay owed in a
            cassa integrazione (``SicknessEpisode.in_wage_guarantee``;
            Unionchimica art. 45 B: "l'80% delle percentuali di retribuzione");
            ``None`` when the CCNL has no such clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    excluded: tuple[str, ...] = ()
    excluded_after_days: int = Field(default=0, ge=0)
    short_illness_accessory_workdays: int | None = Field(default=None, ge=1)
    short_illness_accessory_codes: tuple[str, ...] = ()
    missed_check_days: int | None = Field(default=None, ge=1)
    missed_check_until_end: bool = False
    missed_check_share: Decimal = Field(default=Decimal("0.5"), ge=0, le=1)
    wage_guarantee: bool = False
    wage_guarantee_share: Decimal | None = Field(default=None, gt=0, lt=1)
