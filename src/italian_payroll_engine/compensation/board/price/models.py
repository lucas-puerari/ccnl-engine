"""The price a CCNL sets for the meals and lodging the worker takes.

Turismo Federalberghi, Allegato 1 lett. d (2024 text, p. 58): "il
lavoratore che usufruirà delle somministrazioni dei pasti e dell'alloggio
corrisponderà il relativo prezzo all'azienda fornitrice" (from 1 January
2026: a lunch 1.05, a breakfast 0.19, an overnight stay 1.17 EUR).  FIPE,
Allegato C c. 2: "corrisponderanno il prezzo relativo al singolo pasto"
(0.85 EUR plus four increases of 0.20 from 2018 to 2021).  Both add that
the supply "non è valutabile ai fini contrattuali ed assicurativi": the
price is withheld from the net pay and changes no taxable base.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.agreement.validity.rules import TimeSeries

__all__ = ["BoardPrices"]


class BoardPrices(BaseModel):
    """Prices of the board and lodging the worker takes from the employer.

    Attributes:
        meal: Price of a meal (pranzo or cena).
        breakfast: Price of a breakfast; ``None`` when the CCNL sets none.
        overnight: Price of an overnight stay; ``None`` when the CCNL sets
            none.
        lodging_month: Price of a month of lodging (UNEBA art. 49);
            ``None`` when the CCNL sets none.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    meal: TimeSeries
    breakfast: TimeSeries | None = None
    overnight: TimeSeries | None = None
    lodging_month: TimeSeries | None = None
