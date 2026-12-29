"""Shops, offices and pharmacies: the paid permits of a month without pay.

"Un dodicesimo dei permessi di cui al presente articolo per ogni mese intero di
servizio prestato, non computandosi, a tal fine, i periodi in cui non è dovuta, a
carico del datore di lavoro, retribuzione secondo norma di legge e di contratto":

- Terziario Confesercenti, text of 27 February 2026, art. 161 (PDF p. 121), and
  art. 6 of the protocol of the operatori di vendita (p. 339).
- Distribuzione moderna, text of 29 September 2025, art. 141 c. 7 (p. 45), and
  art. 6 of the protocol (p. 72).
- CED Assoced, art. 119, renewal of 2025 (p. 26) and text of 2022 (p. 86).
- Agenti immobiliari FIAIP, text of 19 May 2025, art. 105 (p. 71).
- Ortofrutticoli e agrumari, text of 2024, art. 56 (p. 49).

Farmacie private, text of 2021, art. 24, nota a verbale (pp. 16-17), the same
agreement for the farmacie rurali sussidiate: "per prestazioni lavorative ridotte
si intendono [...] aspettativa [...]; astensione facoltativa post-partum; o per una
delle altre cause per le quali non è prevista la corresponsione della
retribuzione".

Distribuzione cooperativa, text of 2011, art. 115 c. 5 (p. 153): the same words,
but for a "prestazione lavorativa ridotta, dovuta ad inizio o cessazione del
rapporto di lavoro".  A leave inside the year changes nothing.

The optional parental leave is named in the declaration of CED ("la gravidanza e
il puerperio, l'assenza facoltativa post-partum"), in the one of FIAIP ("l'assenza
facoltativa post-partum") and in the note of the pharmacies: art. 34 c. 5 D.Lgs.
151/2001 lets the agreement say otherwise.  The compulsory maternity of CED
keeps its month: art. 22 of the same decree has no such words.

The hours of a month: 32 / 12 = 2.6667 for the four festivities, 56 / 12 =
4.6667 for the ROL of FIAIP, 66 / 12 = 5.5 in the ortofrutticoli.

"Per il periodo successivo al 180° giorno resta esclusa la maturazione della
retribuzione e di tutti gli istituti contrattuali e di legge": DMO art. 172 c. 3
(p. 53), Confesercenti art. 193 (p. 138).  Injured on 1 January 2026, day 180 is
29 June: June matures 72 / 12 = 6 and 2.6667 hours, July none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    WorkInjuryEvent,
)
from tests.knowledge.italian_payroll_engine.leave.unpaid_absence_cases import (
    HALF,
    MONTH,
    PARENTAL,
    STRIKE,
    absent,
    accrued,
    month,
)

_FERIE = Decimal("2.1667")
_DAY_180 = WorkInjuryEvent(date(2026, 1, 1), date(2026, 12, 31))
_TO_THE_16TH = absent(1, 16, 88)
_LONG_IN_SERVICE = date(2020, 1, 1)

_CONFESERCENTI = "terziario-confesercenti"
_DMO = "dmo-federdistribuzione"


def _parental(last: int) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        date(2026, 4, 1),
        date(2026, 4, last),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
    )


@pytest.mark.parametrize(
    ("ccnl", "level", "hours", "fifteen_days_make_a_month"),
    [
        pytest.param(
            _CONFESERCENTI,
            "IV",
            {"rol": "0", "ex_festivita": "2.6667"},
            True,
            marks=pytest.mark.census("terziario-confesercenti"),
            id="terziario-confesercenti",
        ),
        pytest.param(
            _CONFESERCENTI,
            "OV1",
            {"rol": "6", "ex_festivita": "2.6667"},
            True,
            marks=pytest.mark.census("terziario-confesercenti"),
            id="confesercenti-operatori-di-vendita",
        ),
        pytest.param(
            _DMO,
            "IV",
            {"rol": "0", "ex_festivita": "2.6667"},
            True,
            marks=pytest.mark.census("dmo-federdistribuzione"),
            id="dmo-federdistribuzione",
        ),
        pytest.param(
            _DMO,
            "OV1",
            {"rol": "6", "ex_festivita": "2.6667"},
            True,
            marks=pytest.mark.census("dmo-federdistribuzione"),
            id="dmo-operatori-di-vendita",
        ),
        pytest.param(
            "ced-assoced",
            "4",
            {"rol": "0", "ex_festivita": "2.6667"},
            True,
            marks=pytest.mark.census("ced-assoced"),
            id="ced-assoced",
        ),
        pytest.param(
            "agenti-immobiliari-fiaip",
            "IV",
            {"rol": "4.6667", "ex_festivita": "2.6667"},
            True,
            marks=pytest.mark.census("agenti-immobiliari-fiaip"),
            id="agenti-immobiliari-fiaip",
        ),
        pytest.param(
            "ortofrutticoli-agrumari",
            "4",
            {"rol": "5.5"},
            True,
            marks=pytest.mark.census("ortofrutticoli-agrumari"),
            id="ortofrutticoli-agrumari",
        ),
        pytest.param(
            "farmacie-private-h121",
            "4",
            {"rol": "0", "ex_festivita": "2.6667"},
            False,
            marks=pytest.mark.census("farmacie-private-h121"),
            id="farmacie-private-h121",
        ),
        pytest.param(
            "farmacie-rurali-sussidiate-h121",
            "4",
            {"rol": "0", "ex_festivita": "2.6667"},
            False,
            marks=pytest.mark.census("farmacie-rurali-sussidiate-h121"),
            id="farmacie-rurali-sussidiate-h121",
        ),
    ],
)
def test_a_month_without_pay_matures_no_permit(
    ccnl: str, level: str, hours: dict[str, str], *, fifteen_days_make_a_month: bool
) -> None:
    """Fourteen days paid are no month; the ferie follow their own clause."""
    whole = {"ferie": _FERIE, **{k: Decimal(v) for k, v in hours.items()}}
    none = {"ferie": _FERIE, **dict.fromkeys(hours, Decimal(0))}

    assert accrued(month(ccnl, level)) == whole
    assert accrued(month(ccnl, level, STRIKE)) == whole
    assert accrued(month(ccnl, level, MONTH)) == none
    assert accrued(month(ccnl, level, _TO_THE_16TH)) == none
    assert accrued(month(ccnl, level, HALF)) == (
        whole if fifteen_days_make_a_month else none
    )


@pytest.mark.census("distribuzione-cooperativa-ancc")
def test_a_leave_inside_the_year_keeps_the_permits_of_the_cooperatives() -> None:
    """The clause is for a year cut short by the start or the end."""
    whole = accrued(month("distribuzione-cooperativa-ancc", "4"))

    assert whole["ex_festivita"] == Decimal("2.6667")
    assert accrued(month("distribuzione-cooperativa-ancc", "4", MONTH)) == whole


@pytest.mark.parametrize(
    ("ccnl", "level", "hours", "to_the_15th"),
    [
        pytest.param(
            "ced-assoced",
            "4",
            "2.6667",
            "2.6667",
            marks=pytest.mark.census("ced-assoced"),
            id="ced-assoced",
        ),
        pytest.param(
            "agenti-immobiliari-fiaip",
            "IV",
            "2.6667",
            "2.6667",
            marks=pytest.mark.census("agenti-immobiliari-fiaip"),
            id="agenti-immobiliari-fiaip",
        ),
        pytest.param(
            "farmacie-private-h121",
            "4",
            "2.6667",
            "0",
            marks=pytest.mark.census("farmacie-private-h121"),
            id="farmacie-private-h121",
        ),
        pytest.param(
            "farmacie-rurali-sussidiate-h121",
            "4",
            "2.6667",
            "0",
            marks=pytest.mark.census("farmacie-rurali-sussidiate-h121"),
            id="farmacie-rurali-sussidiate-h121",
        ),
    ],
)
def test_a_parental_leave_matures_no_permit_where_the_text_names_it(
    ccnl: str, level: str, hours: str, to_the_15th: str
) -> None:
    """The days of the leave are out of the month like those without pay."""

    def festivity(*events: ParentalLeaveEvent) -> Decimal:
        return accrued(month(ccnl, level, *events))["ex_festivita"]

    result = accrued(month(ccnl, level, PARENTAL))

    assert festivity() == Decimal(hours)
    assert result == {"ferie": _FERIE, "rol": Decimal(0), "ex_festivita": Decimal(0)}
    assert festivity(_parental(16)) == 0
    assert festivity(_parental(15)) == Decimal(to_the_15th)


@pytest.mark.parametrize(
    ("ccnl", "level"),
    [
        pytest.param(
            _CONFESERCENTI,
            "IV",
            marks=pytest.mark.census("terziario-confesercenti"),
            id="terziario-confesercenti",
        ),
        pytest.param(
            _DMO,
            "IV",
            marks=pytest.mark.census("dmo-federdistribuzione"),
            id="dmo-federdistribuzione",
        ),
    ],
)
def test_a_parental_leave_keeps_the_permits_where_the_text_is_silent(
    ccnl: str, level: str
) -> None:
    """The rule of the law: no reduction of the "riposi"."""
    assert accrued(month(ccnl, level, PARENTAL)) == accrued(month(ccnl, level))


@pytest.mark.parametrize(
    "ccnl",
    [
        pytest.param(
            _CONFESERCENTI,
            marks=pytest.mark.census("terziario-confesercenti"),
            id="terziario-confesercenti",
        ),
        pytest.param(
            _DMO,
            marks=pytest.mark.census("dmo-federdistribuzione"),
            id="dmo-federdistribuzione",
        ),
    ],
)
def test_the_permits_stop_after_day_180_of_an_injury(ccnl: str) -> None:
    """June has twenty-nine days before the 181st, July none; the ferie go on."""

    def hours(of: int, level: str = "IV") -> dict[str, Decimal]:
        return accrued(month(ccnl, level, _DAY_180, of=of, hired=_LONG_IN_SERVICE))

    whole = {"ferie": _FERIE, "rol": Decimal(6), "ex_festivita": Decimal("2.6667")}

    assert hours(6) == whole
    assert hours(7) == {"ferie": _FERIE, "rol": Decimal(0), "ex_festivita": Decimal(0)}
    # The operatori di vendita have an injury article of their own, without it.
    assert hours(7, "OV1") == whole
