"""The Cassa Edile and the riposi annui on the sick and injury days.

The edilizia artigianato CCNL (Art. 21, Art. 27, Art. 28, Allegato B) and
the cooperative CCNL (Art. 58, Art. 66, Art. 67, Allegato C) keep the 18.5%
of ferie and gratifica natalizia during sickness and injury within the
comporto, on the normal hours of the site (40 over 5 days, 8 a day): 18.5%
gross and 14.2% net in sickness, on the injury day and the three INAIL
carenza days after it, 7.4% and 5.7% on days 4-90.  The 4.95% riposi annui
is paid on the carenza days of an illness of at most 6 days and around the
injury day.

March 2026, level 3 operaio, 120 hours worked.  CNA: (1,426.72 + 517.85) /
173 = 11.240289 an hour.  ANCPL: (1,445.31 + 519.54) / 173 = 11.357514.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import Employment
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.events import SicknessEpisode, WorkInjuryEvent
from ccnl_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.ccnl_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.ccnl_engine.support import regular_period

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult
    from ccnl_engine.events import WorkEvent

pytestmark = pytest.mark.legal_scenario

_CNA = "edilizia-artigianato-cna"
_ANCPL = "edilizia-cooperative-ancpl"
_MONDAY = date(2026, 3, 9)


def _march(
    ccnl: str,
    event: WorkEvent,
    *,
    category: WorkerCategory = WorkerCategory.OPERAIO,
    hours: Decimal | None = Decimal(120),
    level: str = "3",
    hired: date = date(2020, 1, 1),
) -> PeriodResult:
    employment = Employment(
        ccnl_id=ccnl,
        level_code=level,
        category=category,
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
    )
    return regular_period(
        employment=employment,
        month=3,
        current_year=employment_only(),
        ordinary_hours_worked=None if hours is None else ContributableHours(hours),
        events=(event,),
    )


def _items(result: PeriodResult) -> dict[str, Decimal]:
    prefix = "2026-03-regular_evt0_"
    return {
        i.item_id.removeprefix(prefix): i.amount
        for i in result.pay_items
        if i.item_id.startswith(prefix)
    }


def _sickness(days: int) -> SicknessEpisode:
    return SicknessEpisode(
        episode_id="e1",
        started_on=_MONDAY,
        ended_on=_MONDAY + timedelta(days=days - 1),
    )


def test_cna_sickness_accrues_the_cassa_on_the_sick_days() -> None:
    """12 days from Monday 9 March: 10 working days, 80 hours, 899.22.

    18.5% = 166.36 earned, 14.2% = 127.69 withheld; no 4.95% on an illness
    of more than 6 days, whose first days the coefficients pay.
    """
    items = _items(_march(_CNA, _sickness(12)))

    assert items["cassa_edile_sickness0"] == Decimal("166.36")
    assert items["cassa_edile_sickness0_accrual"] == Decimal("127.69")
    assert "riposi_annui_sickness0" not in items
    assert items["intg"] == Decimal("227.50")


@pytest.mark.parametrize(
    ("ccnl", "riposi", "cassa", "accrual"),
    [
        (_CNA, "13.35", "49.91", "38.31"),
        (_ANCPL, "13.49", "50.43", "38.71"),
    ],
    ids=["cna", "ancpl"],
)
def test_short_illness_pays_the_riposi_of_its_carenza(
    ccnl: str, riposi: str, cassa: str, accrual: str
) -> None:
    """3 days, Monday to Wednesday: 24 hours.

    CNA 269.77: 4.95% = 13.35, 18.5% = 49.91, 14.2% = 38.31.  ANCPL
    272.58: 13.49, 50.43, 38.71.
    """
    items = _items(_march(ccnl, _sickness(3)))

    assert items["riposi_annui_sickness0"] == Decimal(riposi)
    assert "riposi_annui_sickness0_accrual" not in items
    assert items["cassa_edile_sickness0"] == Decimal(cassa)
    assert items["cassa_edile_sickness0_accrual"] == Decimal(accrual)


def test_cna_injury_bands_and_no_deduction() -> None:
    """Injury Monday 9 March, inability to Friday 20 March.

    Days 0-3 (Monday to Thursday) 32 hours, 359.69: 18.5% = 66.54, net
    51.08.  Days 4-11, six working days, 48 hours, 539.53: 7.4% = 39.93,
    net 30.75.  Riposi: the injury day 89.92 x 4.95% = 4.45, days 1-3
    269.77 x 2.97% = 8.01.  The hours not worked are not paid, so the days
    deduct nothing from the pay.  The TFR base takes the 118.93 of the
    injury percentages beside the 1,672.30 of the hours worked.
    """
    result = _march(_CNA, WorkInjuryEvent(_MONDAY, date(2026, 3, 20)))
    items = _items(result)

    assert items["cassa_edile_injury0"] == Decimal("66.54")
    assert items["cassa_edile_injury0_accrual"] == Decimal("51.08")
    assert items["cassa_edile_injury1"] == Decimal("39.93")
    assert items["cassa_edile_injury1_accrual"] == Decimal("30.75")
    assert items["riposi_annui_injury0"] == Decimal("4.45")
    assert items["riposi_annui_injury1"] == Decimal("8.01")
    assert "abs" not in items
    (tfr,) = [d for d in result.decisions if d.capability == "tfr"]
    assert tfr.inputs["base"] == Decimal("1791.23")


def test_ancpl_injury_riposi_from_the_injury_day() -> None:
    """Art. 67: 4.95% on the injury day and the 3 carenza days, 363.44."""
    items = _items(_march(_ANCPL, WorkInjuryEvent(_MONDAY, date(2026, 3, 20))))

    assert items["riposi_annui_injury0"] == Decimal("17.99")
    assert items["cassa_edile_injury0"] == Decimal("67.24")
    assert items["cassa_edile_injury1"] == Decimal("40.34")
    assert items["cassa_edile_injury1_accrual"] == Decimal("31.07")


def test_ancpl_accrual_stops_at_the_comporto() -> None:
    """Art. 66 (2004): 274 days up to 42 months of seniority.

    Hired in January 2024, 17 months on 4 June 2025, day 274 of an illness
    from that day is Wednesday 4 March.

    Monday 2 to Wednesday 4 March accrue: 24 hours, 272.58, 50.43 and
    38.71; the later days of March, past the comporto, nothing.
    """
    episode = SicknessEpisode(
        episode_id="e1", started_on=date(2025, 6, 4), ended_on=date(2026, 3, 31)
    )

    result = _march(_ANCPL, episode, hours=Decimal(8), hired=date(2024, 1, 1))
    items = _items(result)

    assert items["cassa_edile_sickness0"] == Decimal("50.43")
    assert items["cassa_edile_sickness0_accrual"] == Decimal("38.71")
    assert "cassa_edile_net_without_work" not in {x.id for x in result.limitations}


@pytest.mark.parametrize(
    "event",
    [_sickness(3), WorkInjuryEvent(_MONDAY, date(2026, 3, 20))],
    ids=["short_sickness", "injury"],
)
def test_a_month_without_work_records_the_net_limitation(event: WorkEvent) -> None:
    """Allegato B point 4: no conventional net without any hour worked.

    The short illness earns the riposi in cash beside the Cassa accrual.
    """
    result = _march(_CNA, event, hours=Decimal(0))

    assert "cassa_edile_net_without_work" in {x.id for x in result.limitations}
    assert not result.is_payable


def test_ancpl_operaio_sickness_is_the_hourly_integration_of_art_66() -> None:
    """12 days: days 1-3 at 0.5495, days 4-12 the INPS pays at 0.3795.

    A day is 40 / 6 hours at 11.357514: 75.7168.  3 x 0.5495 = 124.82;
    8 days without the Sundays x 0.3795 = 229.88.
    """
    items = _items(_march(_ANCPL, _sickness(12)))

    assert items["crnz"] == Decimal("124.82")
    assert items["intg"] == Decimal("229.88")


def test_ancpl_impiegato_sickness_is_paid_in_full() -> None:
    """Art. 99: the first 6 months in full, the deduction paid back."""
    items = _items(
        _march(
            _ANCPL,
            _sickness(12),
            category=WorkerCategory.IMPIEGATO,
            hours=None,
            level="5",
        )
    )

    assert items["abs"] == Decimal("1064.78")
    assert items["intg"] + items["crnz"] == items["abs"]


@pytest.mark.parametrize(
    ("months", "comporto", "window"),
    [(12, 274, 15), (48, 365, 18), (80, 456, 24)],
    ids=["two_years", "six_years", "above_six"],
)
def test_ancpl_impiegato_comporto_of_art_99(
    months: int, comporto: int, window: int
) -> None:
    """9 months in 15, 12 in 18, 15 in 24."""
    rules = load_ccnl(_ANCPL).work_rules
    assert rules is not None
    cumulation = rules.sickness_rules_by_category[WorkerCategory.IMPIEGATO].cumulation
    assert cumulation is not None
    band = cumulation.band_of(months)

    assert (band.comporto_days, band.window_months) == (comporto, window)


def test_each_band_records_its_decision() -> None:
    """The injury bands of the Cassa: a final decision of the injury each."""
    result = _march(_CNA, WorkInjuryEvent(_MONDAY, date(2026, 3, 20)))

    decisions = [
        d for d in result.decisions if d.reason_code == "hourly_percentage_on_absence"
    ]
    cassa = [d for d in decisions if "CASSA_EDILE" in d.rule]
    assert [d.capability for d in decisions] == ["workplace_injury"] * 4
    assert [d.amount for d in cassa] == [Decimal("66.54"), Decimal("39.93")]
    assert cassa[1].inputs == {
        "band": "1",
        "hours": Decimal(48),
        "base": Decimal("539.53"),
        "rate": Decimal("0.074"),
        "net_rate": Decimal("0.057"),
        "accrual": Decimal("30.75"),
    }
    assert cassa[0].rule.endswith(":hourly_pay.percentages[CASSA_EDILE].absence")
    assert cassa[0].source is not None
    assert cassa[0].source.page == "30, 42-43, 157"


@pytest.mark.parametrize(
    ("months", "comporto", "window"),
    [(41, 274, 20), (42, 365, 24)],
    ids=["nine_months", "twelve_months"],
)
def test_ancpl_operaio_comporto_of_2004(
    months: int, comporto: int, window: int
) -> None:
    """9 months in 20; 12 in 24 above three years and six months."""
    rules = load_ccnl(_ANCPL).work_rules
    assert rules is not None
    operaio = rules.sickness_rules_by_category[WorkerCategory.OPERAIO]
    (found,) = [
        w
        for w in reversed(operaio.comporto_windows)
        if w.seniority_months_from <= months
    ][:1]

    assert (found.comporto_days, found.window_months) == (comporto, window)


def test_injury_days_count_from_the_injury_before_the_month() -> None:
    """Injury on Monday 23 February: 2-6 March are its days 7-11, at 7.4%.

    Five working days, 40 hours, 449.61: 33.27 gross, 25.63 net; no riposi
    and no day at 18.5%.
    """
    items = _items(_march(_CNA, WorkInjuryEvent(date(2026, 2, 23), date(2026, 3, 6))))

    assert {k: v for k, v in items.items() if "injury" in k} == {
        "cassa_edile_injury1": Decimal("33.27"),
        "cassa_edile_injury1_accrual": Decimal("25.63"),
    }
