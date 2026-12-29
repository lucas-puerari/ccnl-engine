"""The element a firm outside a fund owes is pay of the month, in seven CCNLs.

- Pulizia artigianato, art. 7 punto 4 (CCNL of 18 September 2014, p. 5), and Area
  Meccanica artigianato, art. 11 n. 4 (EBNA print of 2026, PDF p. 37): the element of
  the EBNA "incide su tutti gli istituti retributivi di legge e contrattuali,
  compresi quelli indiretti o differiti, escluso il TFR"; 30.00 for 13 months. The
  25.00 for San.Arti. (art. 18, p. 11; art. 12, pp. 42-43) is an "elemento aggiuntivo
  della retribuzione" too, "così come previsto dal presente CCNL": read the same way.
- Autoscuole, art. 46 (p. 58): the 16.00 of the Fondo EST "rientra nella
  retribuzione globale di fatto".
- Terme, art. 77 VIII (p. 68): the 16.00 "rientra nella retribuzione, di cui
  all'artt. 82 e 83", minimo and contingenza, which art. 24 XII names in the base of
  the maggiorazioni.
- Turismo, art. 163 c. 10 (agreement of 5 July 2024, p. 48): the 14.00 of the FAST
  "rientra nella retribuzione di cui all'articolo 148"; art. 23 c. 3 (p. 13): the
  0.60% of the ente bilaterale is "utile ai fini del calcolo di tutti gli istituti".
- Industria turistica, art. 111 (agreement of 21 December 2024, p. 26): the 16.00 of
  the Fontur and the 0.60% of the EBIT "avranno incidenza su tutti gli istituti
  diretti, indiretti e differiti".

By hand, March 2026, hired on 1 January 2020 (two or three scatti):

- Pulizia, level 5: 1,304.97 + 51.12 + 88.17 + 30.00 = 1,474.26. Ten hours:
  1,474.26 / 173 x 10 = 85.22 and 25% of the minimo alone, 1,304.97 / 173 x 2.5 = 18.86.
  With the 25.00, 1,469.26: 84.93 + 18.86 = 103.79.
- Area Meccanica, level 4: 1,656.98 + 65.16 + 30.00 = 1,752.14; / 173 x 12.5 = 126.60.
  With the 25.00, 1,747.14: 126.24.
- Autoscuole, level 3: 987.04 + 44.94 + 439.83 + 10.33 + 16.00 = 1,498.14; two hours
  at 15%, / 170 x 2.3 = 20.27.
- Terme, level 4: 1,056.20 + 34.86 + 514.86 + 10.32 + 16.00 = 1,632.24; / 173.33 x 10 =
  94.17 and 40% of the pay without the EDR, 1,621.92 / 173.33 x 4 = 37.43.
- Turismo, level 4: 1,660.69 + 66.10 + 14.00 = 1,740.79; / 172 x 13 = 131.57. In the
  small hotels 1,653.98 + 66.10 + 14.00 = 1,734.08; 131.06.
- Industria turistica, level C2: 1,671.59 + 66.10 + 16.00 = 1,753.69; / 172 x 13 =
  132.55.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import OvertimeEvent, SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_PULIZIA = "pulizia-artigianato-confartigianato"
_MECCANICA = "metalmeccanico-artigianato"
_AUTOSCUOLE = "autoscuole-unasca"
_TERME = "aziende-termali-federterme"
_TURISMO = "turismo-federalberghi"
_HOTELS = "turismo-federalberghi-alberghi-minori"
_INDUSTRY = "industria-turistica-federturismo"

pytestmark = pytest.mark.census(
    "pulizia-artigianato-confartigianato",
    "metalmeccanico-artigianato",
    "autoscuole-unasca",
    "aziende-termali-federterme",
    "turismo-federalberghi",
    "turismo-federalberghi-alberghi-minori",
    "industria-turistica-federturismo",
)

_LEVEL = {_PULIZIA: "5", _AUTOSCUOLE: "3", _INDUSTRY: "C2"}
_FUNDS = {
    _PULIZIA: {"ebna", "sanarti"},
    _MECCANICA: {"ebna", "sanarti"},
    _AUTOSCUOLE: {"fondo_est", "ente_bilaterale"},
    _TERME: {"fontur_terme"},
    _TURISMO: {"ebnt", "fast"},
    _HOTELS: {"ebnt", "fast"},
    _INDUSTRY: {"ebit", "fontur"},
}
_DAY = date(2026, 3, 10)
_ENDED = EmploymentPeriod(
    date(2020, 1, 1),
    date(2026, 3, 31),
    ended_by=TerminationCause.DISMISSAL,
    just_cause=False,
)


def _run(
    ccnl_id: str,
    omitted: str,
    *events: WorkEvent,
    **case: Any,  # noqa: ANN401
) -> PeriodResult:
    firm = EmployerProfile(
        headcount=Headcount(20),
        contractual_funds=frozenset(_FUNDS[ccnl_id] - {omitted}),
        patron_saint_day="06-24",
    )
    return commercio_run(
        *events,
        ccnl_id=ccnl_id,
        level_code=_LEVEL.get(ccnl_id, "4"),
        employer=firm,
        **case,
    )


def _sum(result: PeriodResult, text: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if text in i.item_id), Decimal(0))


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "hours", "amount"),
    [
        (_PULIZIA, "ebna", 10, "104.08"),
        (_PULIZIA, "sanarti", 10, "103.79"),
        (_MECCANICA, "ebna", 10, "126.60"),
        (_MECCANICA, "sanarti", 10, "126.24"),
        (_AUTOSCUOLE, "fondo_est", 2, "20.27"),
        (_TERME, "fontur_terme", 10, "131.60"),
        (_TURISMO, "fast", 10, "131.57"),
        (_HOTELS, "fast", 10, "131.06"),
        (_INDUSTRY, "fontur", 10, "132.55"),
    ],
)
def test_the_overtime_holds_the_element(
    ccnl_id: str, omitted: str, hours: int, amount: str
) -> None:
    """The hour is measured on the pay of the month with the element."""
    overtime = OvertimeEvent(_DAY, Decimal(hours))

    assert _sum(_run(ccnl_id, omitted, overtime), "_evt0") == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "element"),
    [
        (_PULIZIA, "ebna", "30.00"),
        (_PULIZIA, "sanarti", "25.00"),
        (_MECCANICA, "ebna", "30.00"),
        (_MECCANICA, "sanarti", "25.00"),
        (_AUTOSCUOLE, "fondo_est", "16.00"),
        (_TERME, "fontur_terme", "16.00"),
        (_TURISMO, "fast", "14.00"),
        (_TURISMO, "ebnt", "9.96"),
        (_HOTELS, "fast", "14.00"),
        (_HOTELS, "ebnt", "9.92"),
        (_INDUSTRY, "fontur", "16.00"),
        (_INDUSTRY, "ebit", "10.03"),
    ],
)
def test_the_month_and_the_thirteenth_pay_it_once(
    ccnl_id: str, omitted: str, element: str
) -> None:
    """Once in the month and once in the 13th, the 0.60% at its December rate."""
    month = _run(ccnl_id, omitted).period_gross - _run(ccnl_id, "").period_gross
    december = {"run": PayrollRun.thirteenth(2026, 12), "month": 12}
    extra = _run(ccnl_id, omitted, **december).period_gross
    whole = _run(ccnl_id, "", **december).period_gross
    raised = {"9.96": "10.17", "9.92": "10.13", "10.03": "10.24"}

    assert month == Decimal(element)
    assert extra - whole == Decimal(raised.get(element, element))


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "thirteenth", "fourteenth"),
    [
        (_PULIZIA, "ebna", "7.50", "0"),
        (_PULIZIA, "sanarti", "6.25", "0"),
        (_MECCANICA, "ebna", "7.50", "0"),
        (_MECCANICA, "sanarti", "6.25", "0"),
        (_AUTOSCUOLE, "fondo_est", "4.00", "12.00"),
        (_TERME, "fontur_terme", "4.00", "12.00"),
        (_TURISMO, "fast", "3.50", "10.50"),
        (_HOTELS, "fast", "3.50", "10.50"),
        (_INDUSTRY, "fontur", "4.00", "12.00"),
    ],
)
def test_the_ratei_of_the_end_hold_it(
    ccnl_id: str, omitted: str, thirteenth: str, fourteenth: str
) -> None:
    """End of March: three twelfths of the 13th and nine of the 14th."""
    end = _run(ccnl_id, omitted, employment_period=_ENDED)
    whole = _run(ccnl_id, "", employment_period=_ENDED)

    for kind, amount in (("thirteenth", thirteenth), ("fourteenth", fourteenth)):
        rateo = _sum(end, f"extra_month_{kind}") - _sum(whole, f"extra_month_{kind}")
        assert rateo == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "amount"),
    [(_PULIZIA, "ebna", "170.10"), (_AUTOSCUOLE, "fondo_est", "204.30")],
)
def test_three_waiting_days_of_illness_hold_it(
    ccnl_id: str, omitted: str, amount: str
) -> None:
    """1,474.26 / 26 = 56.70 a day and 1,498.14 / 22 = 68.10: taken and paid back."""
    ill = SicknessEpisode("E1", date(2026, 3, 9), date(2026, 3, 11))
    result = _run(ccnl_id, omitted, ill)

    assert _sum(result, "_evt0_abs") == Decimal(amount)
    assert _sum(result, "_evt0_crnz") == Decimal(amount)


@pytest.mark.parametrize("omitted", ["ebna", "sanarti"])
@pytest.mark.parametrize("ccnl_id", [_PULIZIA, _MECCANICA])
def test_the_tfr_of_the_artisans_leaves_it_out(ccnl_id: str, omitted: str) -> None:
    """Out of the TFR by the clause: the INPS 0.50% of the 30.00 or 25.00 alone."""
    overtime = OvertimeEvent(_DAY, Decimal(10))
    end = _sum(_run(ccnl_id, omitted, overtime), "tfr_")
    whole = _sum(_run(ccnl_id, "", overtime), "tfr_")

    taken = {"ebna": ("0.15", "0.16"), "sanarti": ("0.12", "0.13")}[omitted]
    assert str(whole - end) in taken


@pytest.mark.census("autoscuole-unasca")
def test_the_element_of_the_ente_stays_apart() -> None:
    """Autoscuole p. 7: 3.00 "direttamente in busta paga", not in the hour."""
    overtime = OvertimeEvent(_DAY, Decimal(10))
    result = _run(_AUTOSCUOLE, "ente_bilaterale", overtime)
    whole = _run(_AUTOSCUOLE, "", overtime)

    assert _sum(result, "_evt0") == _sum(whole, "_evt0")
    assert result.period_gross - whole.period_gross == Decimal("3.00")


@pytest.mark.parametrize(
    ("ccnl_id", "amount"),
    [(_AUTOSCUOLE, "21.41"), (_MECCANICA, "26.33")],
)
def test_a_superminimo_is_in_the_hour(ccnl_id: str, amount: str) -> None:
    """Two hours with 100 a month of the worker's own.

    Autoscuole art. 13 c. 1 n. 3 lists the superminimi in the retribuzione globale:
    1,582.14 / 170 x 2.3. Area Meccanica art. 28 puts them in the retribuzione di
    fatto of the maggiorazioni of art. 22: 1,822.14 / 173 x 2.5.
    """
    own = (IndividualElement("superminimo", Decimal(100)),)
    result = _run(ccnl_id, "", OvertimeEvent(_DAY, Decimal(2)), individual_elements=own)

    assert _sum(result, "_evt0") == Decimal(amount)
