"""Area Tessile/Moda and Chimica artigianato: team work and discontinuous work.

Signed text of 16 July 2024 (PDF a42631366ff4):

- art. 46 (p. 80), textile area: "per le ore di lavoro a squadre, ivi compresa la
  mezz'ora di riposo, [...] una maggiorazione pari all'1,05% della retribuzione di
  fatto", counted by twelfths in the gratifica natalizia and in the TFR; part of the
  "retribuzione di fatto" (art. 33, p. 73), so of the sickness, and of the 8 hours of
  a holiday on a Saturday (art. 111, p. 128);
- art. 48 (pp. 80-81), chimica: the operai of discontinuous work have a week of 50
  hours, those past the eighth of the day at "la paga oraria ridotta al 65%".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    OvertimeEvent,
    ShiftKind,
    ShiftWorkEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")
_TEAM = frozenset({"lavoro_a_squadre"})
_DISCONTINUOUS = frozenset({"discontinuo_50_ore"})


def _pay(
    subsector: str | None,
    *events: WorkEvent,
    kind: str = "regular",
    month: int = 3,
    shift_months: int | None = None,
    **employment: object,
) -> PeriodResult:
    return run(
        kind,
        month,
        ccnl="tessile-moda-artigianato-confartigianato",
        events=events,
        employment={
            "level_code": "D" if subsector == "ceramica" else "3",
            "category": WorkerCategory.OPERAIO,
            "roles": frozenset(),
            **employment,
        },
        employer={
            "subsector": subsector,
            "contractual_funds": frozenset({"ebna", "sanarti"}),
        },
        facts={"thirteenth_shift_months": shift_months},
    )


def _tfr(result: PeriodResult) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account == "tfr_accrual"),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("subsector", "kind", "paid"),
    [
        (None, ShiftKind.DAY, "15.06"),  # 1,551.03 / 173 x 160 x 1.05%
        ("occhialeria", ShiftKind.DAY, "15.27"),  # 1,572.09
        (None, ShiftKind.NIGHT, "493.41"),  # and 33% of the 1,449.54 with it
        ("occhialeria", ShiftKind.NIGHT, "500.11"),
    ],
)
def test_the_hours_in_teams(subsector: str | None, kind: ShiftKind, paid: str) -> None:
    """A hundred and sixty hours of March, in the TFR too.

    By night art. 43 (p. 77) adds 33% "sulla retribuzione di fatto comprensiva, per
    gli addetti a lavoro a squadre, dell'1,05%": 1.05% + 33% x 1.0105 = 34.3965%.
    """
    shifts = ShiftWorkEvent(date(2026, 3, 2), hours=Decimal(160), kind=kind)
    worked, plain = _pay(subsector, shifts), _pay(subsector)
    assert worked.period_gross - plain.period_gross == Decimal(paid)
    assert _tfr(worked) > _tfr(plain)


def test_the_other_area_has_its_own_turns() -> None:
    """Chimica 3% of 1,649.46 by day; the ceramica list has no day shift."""
    shift = ShiftWorkEvent(date(2026, 3, 2), hours=Decimal(160), kind=ShiftKind.DAY)
    chimica = _pay("chimica", shift).period_gross - _pay("chimica").period_gross
    assert chimica == Decimal("45.77")
    with pytest.raises(MissingRuleError, match="day_shift"):
        _pay("ceramica", shift)


@pytest.mark.parametrize(
    ("subsector", "months", "paid"),
    [
        (None, 12, "1622.89"),  # 1,606.03 and 16.86
        (None, 6, "1614.46"),  # half of it
        (None, 0, "1606.03"),
        ("chimica", 12, "1716.46"),
    ],
)
def test_the_twelfths_of_the_thirteenth(
    subsector: str | None, months: int, paid: str
) -> None:
    """A twelfth of the 1.05% for each month of the year in teams."""
    result = _pay(
        subsector, kind="thirteenth", month=12, shift_months=months, roles=_TEAM
    )
    assert str(result.period_gross) == paid


def test_the_sickness_holds_the_team_percentage() -> None:
    """The three waiting days at 80%: 178.97 of 1,551.03, and 1.88 of 16.29 more."""
    sick = SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 20))
    lines = [
        {
            i.item_id.rsplit("_", 1)[-1]: i.amount
            for i in _pay(None, sick, roles=roles).pay_items
            if "_evt" in i.item_id
        }
        for roles in (frozenset[str](), _TEAM)
    ]
    # 80% of 178.97 (1,551.03 x 3 / 26) and of 180.85.
    assert [str(found["crnz"]) for found in lines] == ["143.18", "144.68"]


def test_a_holiday_on_a_saturday_holds_the_team_percentage() -> None:
    """25 April 2026: eight hours of 173 of 1,551.03, 71.72; with 1.05%, 72.48.

    Easter Monday, not worked and inside the month, has its 0.75 too.
    """
    plain, team = (
        _pay(None, month=4, roles=roles).period_gross for roles in (frozenset(), _TEAM)
    )
    assert (str(plain), str(team)) == ("1622.75", "1624.26")


@pytest.mark.parametrize(
    ("subsector", "since", "paid"),
    [
        ("chimica", None, "268.04"),  # 65% of 10 hours of 40, on 1,649.46
        ("vetro", None, "268.04"),
        ("chimica", date(2019, 1, 1), "274.33"),  # three steps of 12.91
    ],
)
def test_the_fifty_hours_of_discontinuous_work(
    subsector: str, since: date | None, paid: str
) -> None:
    """Ten hours a week at 6.20, a month of 43.25: in the pay of every month."""
    own: dict[str, Any] = (
        {}
        if since is None
        else {"seniority": SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS)}
    )
    more = _pay(subsector, roles=_DISCONTINUOUS, **own).period_gross
    assert more - _pay(subsector, **own).period_gross == Decimal(paid)


def test_the_fifty_hours_reach_the_thirteenth_and_not_the_overtime() -> None:
    """1,716.46 x 1.1625 in December; the hour past the fiftieth on 1,649.46."""
    extra = _pay("chimica", kind="thirteenth", month=12, roles=_DISCONTINUOUS)
    assert str(extra.period_gross) == "1995.38"
    hour = OvertimeEvent(date(2026, 3, 2), hours=Decimal(1))
    paid = {
        _pay("chimica", hour, roles=roles).period_gross
        - _pay("chimica", roles=roles).period_gross
        for roles in (frozenset[str](), _DISCONTINUOUS)
    }
    assert paid == {Decimal("11.92")}


def test_the_impiegati_have_no_discontinuous_hours() -> None:
    """Art. 48 is of the "operai addetti ai lavori discontinui"."""
    clerk = WorkerCategory.IMPIEGATO
    paid = _pay("chimica", roles=_DISCONTINUOUS, category=clerk).period_gross
    assert paid == _pay("chimica", category=clerk).period_gross
