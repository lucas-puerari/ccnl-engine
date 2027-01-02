"""Artigianato moda e ceramica: the night percentage in the ferie and the thirteenth.

Signed text of 16 July 2024 (PDF a42631366ff4):

- art. 43 (p. 77), textile area: "lavoro notturno 33%", which "verrà computata agli
  effetti del trattamento per ferie o gratifica natalizia, in ragione di tanti
  dodicesimi quanti sono stati [...] i mesi" with it;
- art. 46 (p. 80): the same for the 1.05% of the teams; by night 1.05% + 33% x
  1.0105 = 34.3965%;
- art. 33 (p. 73), ceramica: the night percentage, 30% outside the shifts (p. 78), is
  part of the "retribuzione di fatto".

Level 3, 1,551.03 in March and 1,606.03 in December 2026; a day of ferie is the month
over 21.625.  Ceramica D, 1,621.73 and 1,680.80.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import LeaveBucket, LeaveTakenEvent, SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")
_NIGHT, _TEAM, _BOTH = (
    "lavoro_notturno",
    "lavoro_a_squadre",
    "lavoro_notturno_a_squadre",
)
_FERIE = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal(5))


def _pay(
    role: str | None,
    *events: WorkEvent,
    subsector: str | None = None,
    kind: str = "regular",
    month: int = 3,
    ended: date | None = None,
    **facts: object,
) -> PeriodResult:
    return run(
        kind,
        month,
        ccnl="tessile-moda-artigianato-confartigianato",
        events=events,
        ended=ended,
        employment={
            "level_code": "D" if subsector == "ceramica" else "3",
            "category": WorkerCategory.OPERAIO,
            "roles": frozenset() if role is None else frozenset({role}),
        },
        employer={
            "subsector": subsector,
            "contractual_funds": frozenset({"ebna", "sanarti"}),
        },
        facts=facts,
    )


@pytest.mark.parametrize(
    ("role", "months", "more"),
    [
        (_NIGHT, 12, "529.99"),  # 1,606.03 x 33%
        (_NIGHT, 6, "264.99"),
        (_NIGHT, 0, "0.00"),
        (_BOTH, 12, "552.42"),  # x 34.3965%
    ],
)
def test_the_thirteenth_holds_the_night_percentage(
    role: str, months: int, more: str
) -> None:
    """December: a twelfth for each month at night."""
    paid = _pay(role, kind="thirteenth", month=12, thirteenth_shift_months=months)
    assert paid.period_gross == Decimal("1606.03") + Decimal(more)


@pytest.mark.parametrize(
    ("role", "share", "more"),
    [
        (_NIGHT, "1", "118.34"),  # 1,551.03 x 33% x 5 / 21.625
        (_NIGHT, "0.5", "59.17"),
        (_BOTH, "1", "123.35"),
    ],
)
def test_the_ferie_hold_the_night_percentage(role: str, share: str, more: str) -> None:
    """Five days of ferie in March, after a year or half a year at night."""
    paid = _pay(role, _FERIE, ferie_shift_share=Decimal(share))
    assert paid.period_gross == Decimal("1551.03") + Decimal(more)


@pytest.mark.parametrize(
    ("share", "more"),
    [("1", "3.77"), ("0.5", "1.88"), ("0", "0.00")],  # 1,551.03 x 1.05% x 5 / 21.625
)
def test_the_ferie_hold_the_team_percentage_by_twelfths(share: str, more: str) -> None:
    """Art. 46: "in ragione di tanti dodicesimi [...] nell'anno solare"."""
    paid = _pay(_TEAM, _FERIE, ferie_shift_share=Decimal(share))
    assert paid.period_gross == Decimal("1551.03") + Decimal(more)


def test_the_months_not_stated_are_asked() -> None:
    """The whole percentage is paid, with a notice that blocks nothing."""
    paid = _pay(_NIGHT, _FERIE)
    (issue,) = [i for i in paid.issues if i.code == "ferie_shift_share_unknown"]
    assert not issue.blocks
    assert paid.period_gross == Decimal("1551.03") + Decimal("118.34")


def test_the_ferie_left_at_the_end_hold_it_too() -> None:
    """Out on 31 March 2026: 33% of the ferie left and of three twelfths."""
    plain, night = (
        {
            item.item_id.split("_2026")[0]: item.amount
            for item in _pay(
                role,
                ended=date(2026, 3, 31),
                ferie_shift_share=Decimal(1),
                thirteenth_shift_months=3,
            ).pay_items
        }
        for role in (None, _NIGHT)
    )
    # 1,551.03 / 12 x 3 = 387.76 and 5 days of 71.72 / 3 = 119.54; x 1.33.
    assert str(plain["extra_month_thirteenth"]) == "387.76"
    assert str(night["extra_month_thirteenth"]) == "515.72"
    assert str(plain["leave_ferie"]) == "119.54"
    assert str(night["leave_ferie"]) == "158.99"


def test_the_night_percentage_is_not_in_a_sickness() -> None:
    """Art. 33 leaves it out of the "retribuzione di fatto" of the textile area."""
    sick = SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 20))
    assert _pay(_NIGHT, sick).period_gross == _pay(None, sick).period_gross


def test_the_ceramica_has_the_night_in_its_pay() -> None:
    """30%: 504.24 of the thirteenth, 112.49 of five days of ferie."""
    extra = _pay(
        _NIGHT,
        subsector="ceramica",
        kind="thirteenth",
        month=12,
        thirteenth_shift_months=12,
    )
    assert extra.period_gross == Decimal("1680.80") + Decimal("504.24")
    ferie = _pay(_NIGHT, _FERIE, subsector="ceramica")
    assert ferie.period_gross == Decimal("1621.73") + Decimal("112.49")
