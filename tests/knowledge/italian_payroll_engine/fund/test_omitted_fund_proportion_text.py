"""The element in place of a fund in six more CCNLs, whole or by the hours.

It is pay of the month by its own clause:

- Metalmeccanico Confapi (2017, p. 131, point 2) and Logistica, artisan section,
  art. 1 point 4 (pp. 103-104): "incide su tutti gli istituti retributivi di legge
  e contrattuali, compresi quelli indiretti o differiti, escluso il TFR"; 25.00 and
  30.00 for 13 months, "proporzionalmente all'orario di lavoro". The 25.00 for
  SAN.ARTI. (art. 2, p. 107), 14 months, is read the same way.
- Studi professionali, art. 13 (p. 31): 43.00 for 14 months, "incluso il
  trattamento di fine rapporto", "non è riproporzionabile".
- Agenzie di viaggio, art. 161 c. 12 (p. 63): 16.00 "rientra nella retribuzione, di
  cui all'articolo 143".
- CED, renewal of 28 July 2025: EBCE (art. 221, p. 37) 30.00 "rientra nella
  retribuzione di fatto", "non è riproporzionabile"; EASI (art. 268, p. 45) 40.00
  "utile ai fini di tutti gli istituti contrattuali, compreso il TFR".

A clause silent on the part time follows the hours: D.Lgs. 81/2015 art. 7 c. 2. So
the 16.00 of the Fontur (Industria turistica, art. 111) are 8.00 at half time.

By hand, March 2026, hired on 1 January 2020, ten hours of overtime by day:

- Confapi, level 4: 2,049.91 + 80.25 + 10.33 + 25.00 = 2,165.49; / 173 x 12 = 150.21.
- Logistica, level 3, without the EDR of 2021: 1,916.84 + 72.81 + 30.00 + 30.00 =
  2,049.65; / 168 x 13 = 158.60. With the 25.00: 158.22. Drivers C3: 1,971.61 + 74.37
  + 50.00 + 30.00 = 2,125.98: 164.51; with the 25.00: 164.12.
- Studi, level 3: 1,706.37 + 44.00 + 43.00 = 1,793.37; / 170 x 11.5 = 121.32.
- Agenzie di viaggio, level 4, both EST and EBNT unremitted: 1,640.69 + 66.10
  + 16.00 + 9.84 = 1,732.63; / 172 x 13 = 130.95.
- CED, level 4: the hour on 1,732.26 + 30.00, / 173 x 10 = 101.86, and 15% of the
  minimo, 1,732.26 / 173 x 1.5 = 15.02 (arts. 104, 167 and 168). With the 40.00:
  102.44 + 15.02.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_CONFAPI = "metalmeccanico-confapi"
_STAFF = "logistica-trasporto-confetra"
_DRIVERS = "logistica-trasporto-confetra-viaggiante"
_STUDI = "studi-professionali-confprofessioni"
_TRAVEL = "agenzie-viaggio-fiavet"
_CED = "ced-assoced"
_INDUSTRY = "industria-turistica-federturismo"

pytestmark = pytest.mark.census(
    "metalmeccanico-confapi",
    "logistica-trasporto-confetra",
    "logistica-trasporto-confetra-viaggiante",
    "studi-professionali-confprofessioni",
    "agenzie-viaggio-fiavet",
    "ced-assoced",
    "industria-turistica-federturismo",
)

_LEVEL = {_STAFF: "3", _DRIVERS: "C3", _STUDI: "3", _INDUSTRY: "C2"}
_FUNDS = {
    _CONFAPI: {"ebm"},
    _STAFF: {"ebna", "sanarti"},
    _DRIVERS: {"ebna", "sanarti"},
    _STUDI: {"cadiprof", "ebipro"},
    _TRAVEL: {"fondo_est"},
    _CED: {"ebce", "easi"},
    _INDUSTRY: {"ebit", "fontur"},
}
_THIRTEENTH = {"run": PayrollRun.thirteenth(2026, 12), "month": 12}
_FOURTEENTH = {"run": PayrollRun.fourteenth(2026, 6), "month": 6}
_HALF = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}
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
        subsector="artigianato" if ccnl_id in {_STAFF, _DRIVERS} else None,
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


def _more(ccnl_id: str, omitted: str, **case: Any) -> Decimal:  # noqa: ANN401
    """Return what a firm that omits the fund pays more.

    Returns:
        The difference of the gross with a firm that pays it.
    """
    outside, inside = (_run(ccnl_id, o, **case) for o in (omitted, ""))
    return outside.period_gross - inside.period_gross


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "amount"),
    [
        (_CONFAPI, "ebm", "150.21"),
        (_STAFF, "ebna", "158.60"),
        (_STAFF, "sanarti", "158.22"),
        (_DRIVERS, "ebna", "164.51"),
        (_DRIVERS, "sanarti", "164.12"),
        (_STUDI, "cadiprof", "121.32"),
        (_STUDI, "ebipro", "121.32"),
        (_TRAVEL, "fondo_est", "130.95"),
        (_CED, "ebce", "116.88"),
        (_CED, "easi", "117.46"),
    ],
)
def test_the_hour_of_overtime_holds_the_element(
    ccnl_id: str, omitted: str, amount: str
) -> None:
    """The hour is measured on the pay of the month with the element."""
    result = _run(ccnl_id, omitted, OvertimeEvent(date(2026, 3, 10), Decimal(10)))

    assert _sum(result, "_evt0") == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "month", "half"),
    [
        (_CONFAPI, "ebm", "25.00", "12.50"),
        (_STAFF, "ebna", "30.00", "15.00"),
        (_STAFF, "sanarti", "25.00", "12.50"),
        (_DRIVERS, "ebna", "30.00", "15.00"),
        (_DRIVERS, "sanarti", "25.00", "12.50"),
        (_STUDI, "cadiprof", "43.00", "43.00"),
        (_TRAVEL, "fondo_est", "16.00", "8.00"),
        (_CED, "ebce", "30.00", "30.00"),
        (_CED, "easi", "40.00", "20.00"),
        (_INDUSTRY, "fontur", "16.00", "8.00"),
    ],
)
def test_a_part_timer_has_it_whole_only_where_the_text_says_so(
    ccnl_id: str, omitted: str, month: str, half: str
) -> None:
    """Twenty hours of forty: by the hours, but for the Studi and the EBCE."""
    assert _more(ccnl_id, omitted) == Decimal(month)
    assert _more(ccnl_id, omitted, **_HALF) == Decimal(half)


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "thirteenth", "fourteenth"),
    [
        (_STAFF, "ebna", "30.00", "0"),
        (_STAFF, "sanarti", "25.00", "25.00"),
        (_DRIVERS, "ebna", "30.00", "0"),
        (_DRIVERS, "sanarti", "25.00", "25.00"),
        (_STUDI, "cadiprof", "43.00", "43.00"),
        (_STUDI, "ebipro", "43.00", "43.00"),
        (_TRAVEL, "fondo_est", "16.00", "16.00"),
        (_CED, "ebce", "30.00", "30.00"),
        (_CED, "easi", "40.00", "40.00"),
    ],
)
def test_the_payments_beyond_the_twelve_months(
    ccnl_id: str, omitted: str, thirteenth: str, fourteenth: str
) -> None:
    """Thirteen payments of the EBNA: the thirteenth is in the 13th."""
    assert _more(ccnl_id, omitted, **_THIRTEENTH) == Decimal(thirteenth)
    assert _more(ccnl_id, omitted, **_FOURTEENTH) == Decimal(fourteenth)


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "thirteenth", "fourteenth"),
    [
        (_CONFAPI, "ebm", "6.25", "0"),
        (_STAFF, "ebna", "7.50", "0"),
        (_STAFF, "sanarti", "6.25", "18.75"),
        (_DRIVERS, "ebna", "7.50", "0"),
        (_DRIVERS, "sanarti", "6.25", "18.75"),
        (_STUDI, "cadiprof", "10.75", "32.25"),
        (_TRAVEL, "fondo_est", "4.00", "12.00"),
        (_CED, "ebce", "7.50", "22.50"),
        (_CED, "easi", "10.00", "30.00"),
    ],
)
def test_the_ratei_of_the_end_have_their_part(
    ccnl_id: str, omitted: str, thirteenth: str, fourteenth: str
) -> None:
    """End of March: three twelfths of the 13th and nine of the 14th."""
    end = _run(ccnl_id, omitted, employment_period=_ENDED)
    whole = _run(ccnl_id, "", employment_period=_ENDED)

    for kind, amount in (("thirteenth", thirteenth), ("fourteenth", fourteenth)):
        rateo = _sum(end, f"extra_month_{kind}") - _sum(whole, f"extra_month_{kind}")
        assert rateo == Decimal(amount)


@pytest.mark.census("ced-assoced")
@pytest.mark.parametrize(
    ("code", "day", "firm", "worker", "element"),
    [
        ("ebce", date(2025, 7, 31), "8", "3", "26"),
        ("ebce", date(2025, 8, 31), "8", "3", "30"),
        ("ebce", date(2025, 9, 1), "11", "4", "30"),
        ("easi", date(2025, 8, 31), "15", "2", "36"),
        ("easi", date(2025, 9, 30), "15", "2", "40"),
        ("easi", date(2025, 10, 1), "17", "2.5", "40"),
    ],
)
def test_the_amounts_of_the_ced_renewal(
    code: str, day: date, firm: str, worker: str, element: str
) -> None:
    """EBCE 15.00 from September 2025, EASI 234.00 a year from October.

    The 30.00 are due "dal mese successivo alla stipulazione" of 28 July 2025.
    """
    funds = load_ccnl(_CED).parameters.health_funds
    (fund,) = (f for f in funds if f.code == code)
    shares = (fund.employer, fund.employee, fund.alternative)
    amounts = [s.monthly.value_at(day) for s in shares if s and s.monthly]

    assert amounts == [Decimal(firm), Decimal(worker), Decimal(element)]


@pytest.mark.census("ced-assoced")
def test_the_shares_of_the_ced_are_on_twelve_months() -> None:
    """11.00 + 17.00 of the firm and 4.00 + 2.50 of the worker; none in the 13th."""
    month, thirteenth = _run(_CED, ""), _run(_CED, "", **_THIRTEENTH)

    for code, firm, worker in (("ebce", "11.00", "4.00"), ("easi", "17.00", "2.50")):
        shares = {
            i.item_id.rsplit("_", 1)[1]: i.amount
            for i in month.pay_items
            if i.item_id.startswith(code)
        }
        assert shares["er"] == Decimal(firm)
        assert shares["emp"] == Decimal(worker)
        assert not _sum(thirteenth, code)
