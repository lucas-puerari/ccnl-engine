"""Confesercenti: missions, transfers and the diaria of the operatori di vendita.

Text of 27 February 2026 (PDF pages).  Art. 183 (p. 132): "una diaria non
inferiore al doppio della quota giornaliera della retribuzione di fatto", a third
less without a night away, 10% less past a month or for habitual travel, "fatta
eccezione per gli operatori di vendita".  Arts. 184 and 185 (p. 133): 70% of the
daily quota for the furniture staff; 50%, 80% and 120% for the goods drivers away
9 to 11, up to 16 and up to 24 hours.  Art. 186 (p. 134): the same diaria "per sé
e per ciascun convivente a carico; per i figli conviventi a carico la diaria è
ridotta a tre quinti".  Art. 130 (p. 107): a quadro has it for the days of notice
not given.  Protocol 1 art. 10 (p. 340): ten days of diaria, or twenty and one for
each child; art. 11 (pp. 340-341): "La diaria fissa costituirà ad ogni effetto per
il 50% parte integrante della retribuzione", and 2/5 of it for a day not travelled.

By hand, March 2026, a worker hired in 2020 with two scatti.  Level IV: 1,257.46 +
524.22 + 2 x 20.66 = 1,823.00, a day over 26 is 70.1154.  Mission 140.23; without
the night 93.49; habitual 126.21; long without the night 84.14.  Goods 35.06,
56.09, 84.14; furniture 49.08.  Transfer with one dependant and two children 2 x
140.23 + 2 x 84.14 = 448.74.  Quadro: (2,183.09 + 540.37 + 260.76 + 2 x 25.46) x 2 /
26 = 3,035.14 / 13 = 233.47.

OV1, a diaria fissa of 60: ten days 600, twenty-two 1,320.  Twelve days not
travelled 12 x 24 = 288.  Ten days outside the comune, 600: half, 300, in the TFR
base, 300 / 13.5 = 22.22.  An average of 1,000 a month is 500 of pay: 500 in an
extra month; three days of ferie, or the three waiting days of an illness, 500 x 3
/ 26 = 57.69; the 45 days of notice of six years 500 x 14 / 12 x 1.5 = 875.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun, PeriodFacts
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import (
    LeaveTakenEvent,
    NoticeIndemnityEvent,
    SicknessEpisode,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import CommissionFacts, EmploymentPeriod
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("terziario-confesercenti")

_DAY = date(2026, 3, 9)
_FERIE = LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(3))
_ILLNESS = SicknessEpisode("E1", date(2026, 3, 2), date(2026, 3, 4))
_NOTICE = NoticeIndemnityEvent(date(2026, 3, 31))
_DISMISSED = EmploymentPeriod(
    date(2020, 1, 1),
    date(2026, 3, 31),
    TerminationCause.DISMISSAL,
    just_cause=False,
)


def _trip(**changes: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 2,
        "outside_municipality": True,
        "meals_lodging": "none",
        "overnight": True,
        "tfr_base": "none",
        **changes,
    }
    return TravelAllowanceEvent(**fields)  # type: ignore[arg-type]


def _run(
    *events: WorkEvent,
    level: str = "IV",
    average: str = "0",
    run: PayrollRun | None = None,
    **worker: object,
) -> PeriodResult:
    return commercio_run(
        *events,
        run=run,
        month=run.month if run else 3,
        employer=None,
        facts=PeriodFacts(
            commission=CommissionFacts(twelve_month_average=Decimal(0)),
            agreed_diaria_average=Decimal(average),
        )
        if level == "OV1"
        else None,
        ccnl_id="terziario-confesercenti",
        level_code=level,
        **worker,
    )


def _inputs(result: PeriodResult) -> dict[str, object]:
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance"
        and d.reason_code != "caller_supplied_amount"
    )
    return {**decision.inputs, "taxable": decision.amount}


@pytest.mark.parametrize(
    ("changes", "daily"),
    [
        ({}, "140.23"),
        ({"overnight": False}, "93.49"),
        ({"habitual_travel": True}, "126.21"),
        ({"mission_over_month": True, "overnight": False}, "84.14"),
    ],
    ids=["night-away", "no-night", "habitual", "long-no-night"],
)
def test_the_diaria_of_art_183(changes: dict[str, object], daily: str) -> None:
    """Twice the daily pay, with the two reductions."""
    assert _inputs(_run(_trip(**changes)))["daily_amount"] == Decimal(daily)


@pytest.mark.parametrize(
    ("role", "changes", "daily"),
    [
        ("trasporto_merci", {"hours_away": Decimal(8)}, "0"),
        ("trasporto_merci", {"hours_away": Decimal(11)}, "35.06"),
        ("trasporto_merci", {"hours_away": Decimal("11.5")}, "56.09"),
        ("trasporto_merci", {"hours_away": Decimal("16.5")}, "84.14"),
        ("trasporto_mobili", {}, "49.08"),
    ],
    ids=["under-9", "11", "past-11", "past-16", "furniture"],
)
def test_the_flat_shares_of_arts_184_and_185(
    role: str, changes: dict[str, object], daily: str
) -> None:
    """A share of the daily quota in place of the diaria."""
    result = _run(_trip(**changes), roles=frozenset({role}))
    assert _inputs(result)["daily_amount"] == Decimal(daily)


@pytest.mark.parametrize(
    ("family", "daily"),
    [({}, "140.23"), ({"dependants": 1, "dependent_children": 2}, "448.74")],
    ids=["alone", "family"],
)
def test_the_transfer_of_art_186(family: dict[str, object], daily: str) -> None:
    """A diaria each, three fifths of it for a child."""
    result = _run(_trip(relocation=True, **family))
    assert _inputs(result)["daily_amount"] == Decimal(daily)


def test_the_notice_of_a_transfer_not_given_to_a_quadro() -> None:
    """Art. 130: twenty days of notice missing, at the diaria of art. 183."""
    result = _run(_trip(days=20), level="Q")
    assert _inputs(result)["daily_amount"] == Decimal("233.47")


@pytest.mark.parametrize(
    ("family", "amount"),
    [({}, "600.00"), ({"dependants": 1, "dependent_children": 2}, "1320.00")],
    ids=["alone", "family-two-children"],
)
def test_the_transfer_of_an_operatore_di_vendita(
    family: dict[str, object], amount: str
) -> None:
    """Ten or twenty-two days of the diaria fissa; half is exempt."""
    trip = _trip(relocation=True, daily_amount=Decimal(60), **family)
    exempt = _inputs(_run(trip, level="OV1"))["exempt_amount"]
    assert isinstance(exempt, Decimal)
    assert exempt * 2 == Decimal(amount)


def test_an_operatore_di_vendita_has_no_diaria_of_art_183() -> None:
    """None without the agreed amount, and a notice."""
    result = _run(_trip(), level="OV1")
    assert _inputs(result)["daily_amount"] == Decimal(0)
    assert "travel_diaria_agreed" in {i.code for i in result.issues}


def test_a_day_not_travelled_pays_two_fifths() -> None:
    """Twelve days at 24, taxable in full."""
    idle = _trip(
        days=12,
        outside_municipality=False,
        not_travelled=True,
        daily_amount=Decimal(60),
    )
    inputs = _inputs(_run(idle, level="OV1"))
    assert inputs["taxable"] == Decimal("288.00")
    assert inputs["exempt_amount"] == Decimal(0)


def test_half_of_the_diaria_enters_the_tfr_base() -> None:
    """600 paid, 300 in the base: 22.22 of TFR."""
    trip = {"days": 10, "daily_amount": Decimal(60)}
    halved, out = (
        sum(
            i.amount
            for i in _run(
                _trip(**trip, **base), level="OV1", seniority=new_hire(2026)
            ).pay_items
            if i.kind == "tfr_accrual_item"
        )
        for base in ({"tfr_base": None}, {"tfr_base": "none"})
    )
    assert halved - out == Decimal("22.22")


@pytest.mark.parametrize(
    ("run", "event", "period", "more"),
    [
        (PayrollRun.thirteenth(2026, 12), None, None, "500.00"),
        (PayrollRun.fourteenth(2026, 6), None, None, "500.00"),
        (None, _FERIE, None, "57.69"),
        (None, _ILLNESS, None, "57.69"),
        (None, _NOTICE, _DISMISSED, "875.00"),
    ],
    ids=["tredicesima", "quattordicesima", "ferie", "sickness", "notice"],
)
def test_half_of_the_average_is_pay(
    run: PayrollRun | None,
    event: WorkEvent | None,
    period: EmploymentPeriod | None,
    more: str,
) -> None:
    """An average diaria of 1,000 a month is 500 of pay."""
    events = () if event is None else (event,)
    worker = {} if period is None else {"employment_period": period}
    paid, none = (
        _run(*events, level="OV1", average=average, run=run, **worker)
        for average in ("1000", "0")
    )
    if event is _NOTICE:
        kind = "notice_indemnity_item"
        (after,), (before,) = (
            [i.amount for i in result.pay_items if i.kind == kind]
            for result in (paid, none)
        )
        assert after - before == Decimal(more)
    else:
        assert paid.period_gross - none.period_gross == Decimal(more)
