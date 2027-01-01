"""Bands by the day the act is received: Pulizia artigianato art. 50.

"La modifica inerente al periodo di preavviso [...] troverà applicazione per
i licenziamenti e le dimissioni effettuate a decorrere dal 1° febbraio 2026."
"""

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.band.rules import in_force

_CCNL = "pulizia-artigianato-confartigianato"
_D = TerminationCause.DISMISSAL


def test_the_bundled_ladders_split_by_the_act_date() -> None:
    """The operai ladder of level 6 has a band before and after February."""
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    assert rules.notice is not None
    days = [
        band.days
        for received in (date(2026, 1, 31), date(2026, 2, 1))
        if (
            band := rules.notice.band(
                "6", _D, 130, WorkerCategory.OPERAIO, received_on=received
            )
        )
    ]

    assert days == [10, 20]


_WINDOW = NoticeBand(
    levels=("1",),
    causes=(_D,),
    days=6,
    acts_from=date(2026, 2, 1),
    acts_until=date(2026, 2, 28),
)


@pytest.mark.parametrize(
    ("received", "expected"),
    [
        (None, False),
        (date(2026, 1, 31), False),
        (date(2026, 2, 1), True),
        (date(2026, 2, 28), True),
        (date(2026, 3, 1), False),
    ],
)
def test_a_band_of_some_acts_needs_a_day_within_them(
    received: date | None, *, expected: bool
) -> None:
    """Both ends are inclusive; an unknown day matches no window."""
    assert in_force(_WINDOW, received) is expected


def test_a_band_of_any_act_is_always_in_force() -> None:
    """No window: any day, or none."""
    assert in_force(NoticeBand(levels=("1",), causes=(_D,), days=6), None)
