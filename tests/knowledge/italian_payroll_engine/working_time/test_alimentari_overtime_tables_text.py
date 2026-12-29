"""Alimentari art. 31, every row of the twelve tables, PDF pp. 87-92.

Each column gives the overtime above 40 hours by day ("diurno"), at night
("feriale notturno"), on a holiday ("festivo (oltre 8 ore)") and, where
printed, on a holiday night.  Art. 31: "Le maggiorazioni non sono
cumulabili, per cui quella maggiore assorbe la minore".  So:

- without a holiday-night row, a holiday night pays the greater of the
  holiday and the night rate;
- a holiday-night row lower than the holiday rate (bevande gassate operai
  30%, birra e malto 45% in both columns) is absorbed by the holiday rate;
- the row of the turnisti "in aggiunta al lavoro notturno di 8 ore iniziato
  alle 22" is absorbed by the night overtime wherever it is lower (every
  table but the birra e malto impiegati, 100%), and the distillatori operai
  "non compreso in turno" 35% by their 45% day rate.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.models import WorkKind
from italian_payroll_engine.working_time.subsector.rules import with_subsector

if TYPE_CHECKING:
    from decimal import Decimal

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_CCNL = load_ccnl("alimentari-federalimentare")
_KINDS = (WorkKind.WEEKDAY, WorkKind.NIGHT, WorkKind.HOLIDAY, WorkKind.NIGHT_HOLIDAY)


def _rates(
    subsector: str, category: WorkerCategory, *, turnista: bool
) -> tuple[str, ...]:
    """Return the day, night, holiday and holiday-night rates of a column.

    Returns:
        The four rates as text, ``-`` for a kind the column does not pay.
    """
    ccnl, unknown = with_subsector(_CCNL, subsector, category)
    assert not unknown
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    general: dict[WorkKind, Decimal] = {}
    specific: dict[WorkKind, Decimal] = {}
    for band in supplements.overtime_bands:
        value = band.rate.periods[-1].value
        assert value is not None
        if band.shift_workers is not None and band.shift_workers != turnista:
            continue
        target = general if band.shift_workers is None else specific
        for kind in band.applies_to_kinds:
            assert kind not in target, band.code
            target[kind] = value
    found = general | specific
    return tuple(f"{found[kind]:.2f}" if kind in found else "-" for kind in _KINDS)


_TABLES = [
    # subsector, column, day, night, holiday, holiday night, turnista night
    ("carni", _O, "0.45 0.50 0.60 0.60", "0.50"),  # turnisti 45%
    ("lattiero_caseari", _I, "0.45 0.50 0.60 0.60", "0.50"),
    ("vini_liquori", _O, "0.45 0.50 0.60 0.60", "0.50"),  # turnisti 40%
    ("vini_liquori", _I, "0.45 0.70 0.90 1.00", "0.70"),
    ("bevande_gassate", _O, "0.45 0.40 0.45 0.45", "0.40"),  # festivo notturno 30%
    ("bevande_gassate", _I, "0.45 0.60 0.80 0.85", "0.60"),
    ("acque_minerali", _O, "0.45 0.48 0.60 0.60", "0.48"),  # turnisti 42%
    ("acque_minerali", _I, "0.45 0.65 0.90 1.00", "0.65"),
    ("birra_malto", _O, "0.45 0.50 0.60 0.60", "0.50"),  # festivo e notturno 45%
    ("birra_malto", _I, "0.45 0.65 0.90 0.90", "1.00"),  # turnisti 100%
    ("conserve_vegetali", _O, "0.45 0.50 0.60 0.60", "0.50"),  # turnisti 40%
    ("conserve_vegetali", _I, "0.45 0.50 0.65 0.70", "0.50"),
    ("alimentari_varie", _O, "0.45 0.60 0.60 0.60", "0.60"),  # turnisti 50%
    ("alimentari_varie", _I, "0.45 0.65 0.90 1.00", "0.65"),
    ("risiera", _O, "0.45 0.55 0.60 0.60", "0.55"),  # turnisti 35%
    ("risiera", _I, "0.45 0.65 0.90 1.00", "0.65"),
    ("molitoria_pastificazione", _O, "0.45 0.50 0.55 0.55", "0.50"),  # turnisti 30%
    ("molitoria_pastificazione", _I, "0.45 0.65 0.90 1.00", "0.65"),
    ("conserve_ittiche", _O, "0.45 0.45 0.50 0.50", "0.45"),  # turnisti 35%
    ("conserve_ittiche", _I, "0.45 0.50 0.65 0.70", "0.50"),
    ("avicoli", _O, "0.45 0.65 0.90 1.00", "0.65"),  # turnisti 45%
    ("avicoli", _I, "0.45 0.65 0.90 1.00", "0.65"),
]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("subsector", "category", "rates", "turnista_night"),
    _TABLES,
    ids=[f"{s}-{c.value}" for s, c, _, _ in _TABLES],
)
def test_the_overtime_column(
    subsector: str, category: WorkerCategory, rates: str, turnista_night: str
) -> None:
    """The four overtime rates of the column, and the night rate of a turnista."""
    assert _rates(subsector, category, turnista=False) == tuple(rates.split())
    assert _rates(subsector, category, turnista=True)[1] == turnista_night


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize("category", [_O, _I], ids=["operaio", "impiegato"])
def test_the_distillatori_columns(category: WorkerCategory) -> None:
    """Row 7 "feriali a turni" 60% for the turnisti; row 10 night 40% operai only."""
    night = "0.40" if category is _O else "-"
    assert _rates("distillatori", category, turnista=False) == (
        "0.45",
        night,
        "0.60",
        "0.60",
    )
    assert _rates("distillatori", category, turnista=True)[0] == "0.60"


_ORDINARY = [
    # subsector, column, {work: rate}: rows 2, 4, 5, the night shift row
    # (raised by 3 points from 2009 where below 22.5%, p. 92), the ordinary
    # holiday night, the Saturday or sixth day and the Sunday with rest.
    (
        "carni",
        _O,
        {
            "rest_day": "0.5",
            "holiday": "0.5",
            "night": "0.4",
            "night_shift": "0.3",
            "night_holiday": "0.5",
            "sunday": "0.1",
        },
    ),
    (
        "carni",
        _I,
        {
            "rest_day": "0.5",
            "holiday": "0.5",
            "night": "0.4",
            "night_shift": "0.3",
            "night_holiday": "0.5",
            "sunday": "0.1",
        },
    ),
    (
        "vini_liquori",
        _O,
        {
            "rest_day": "0.5",
            "holiday": "0.5",
            "night": "0.4",
            "night_shift": "0.225",
            "night_holiday": "0.5",
            "sunday": "0.1",
        },
    ),
    (
        "vini_liquori",
        _I,
        {
            "rest_day": "0.65",
            "holiday": "0.65",
            "night": "0.5",
            "night_shift": "0.225",
            "night_holiday": "0.65",
            "sunday": "0.1",
        },
    ),
    (
        "bevande_gassate",
        _O,
        {
            "rest_day": "0.4",
            "holiday": "0.4",
            "night": "0.3",
            "night_shift": "0.21",
            "sunday": "0.1",
        },
    ),
    (
        "bevande_gassate",
        _I,
        {
            "rest_day": "0.6",
            "holiday": "0.6",
            "night": "0.45",
            "night_shift": "0.18",
            "sunday": "0.1",
        },
    ),
    (
        "acque_minerali",
        _O,
        {
            "rest_day": "0.48",
            "holiday": "0.48",
            "night": "0.42",
            "night_shift": "0.225",
            "night_holiday": "0.48",
            "sunday": "0.1",
        },
    ),
    (
        "acque_minerali",
        _I,
        {
            "rest_day": "0.65",
            "holiday": "0.65",
            "night": "0.5",
            "night_shift": "0.21",
            "night_holiday": "0.65",
            "sunday": "0.1",
        },
    ),
    (
        "distillatori",
        _O,
        {
            "rest_day": "0.55",
            "holiday": "0.5",
            "night": "0.55",
            "night_shift": "0.15",
            "sunday": "0.1",
        },
    ),
    (
        "distillatori",
        _I,
        {
            "rest_day": "0.55",
            "holiday": "0.5",
            "night": "0.5",
            "night_shift": "0.15",
            "sunday": "0.1",
        },
    ),
    (
        "birra_malto",
        _O,
        {
            "rest_day": "0.5",
            "holiday": "0.5",
            "night": "0.45",
            "night_shift": "0.3",
            "saturday_sixth_day": "0.5",
            "sunday": "0.1",
        },
    ),
    (
        "birra_malto",
        _I,
        {
            "rest_day": "0.7",
            "holiday": "0.65",
            "night": "0.5",
            "night_shift": "0.3",
            "saturday_sixth_day": "0.5",
            "sunday": "0.1",
        },
    ),
    (
        "conserve_vegetali",
        _O,
        {
            "rest_day": "0.5",
            "holiday": "0.5",
            "night": "0.4",
            "night_shift": "0.225",
            "night_holiday": "0.45",
            "sunday": "0.1",
        },
    ),
    (
        "conserve_vegetali",
        _I,
        {
            "rest_day": "0.5",
            "holiday": "0.5",
            "night": "0.4",
            "night_shift": "0.225",
            "night_holiday": "0.45",
            "sunday": "0.1",
        },
    ),
    (
        "alimentari_varie",
        _O,
        {
            "rest_day": "0.5",
            "holiday": "0.5",
            "night": "0.5",
            "night_shift": "0.3",
            "sunday": "0.1",
        },
    ),
    (
        "alimentari_varie",
        _I,
        {
            "rest_day": "0.65",
            "holiday": "0.65",
            "night": "0.5",
            "night_shift": "0.21",
            "sunday": "0.1",
        },
    ),
    (
        "risiera",
        _O,
        {
            "rest_day": "0.55",
            "holiday": "0.55",
            "night": "0.45",
            "night_shift": "0.27",
            "sunday": "0.1",
        },
    ),
    (
        "risiera",
        _I,
        {
            "rest_day": "0.56",
            "holiday": "0.65",
            "night": "0.45",
            "night_shift": "0.165",
            "sunday": "0.1",
        },
    ),
    (
        "molitoria_pastificazione",
        _O,
        {
            "rest_day": "0.5",
            "holiday": "0.5",
            "night": "0.4",
            "night_shift": "0.24",
            "sunday": "0.1",
        },
    ),
    (
        "molitoria_pastificazione",
        _I,
        {
            "rest_day": "0.56",
            "holiday": "0.65",
            "night": "0.5",
            "night_shift": "0.165",
            "sunday": "0.1",
        },
    ),
    (
        "conserve_ittiche",
        _O,
        {
            "rest_day": "0.4",
            "holiday": "0.4",
            "night": "0.35",
            "night_shift": "0.21",
            "sunday": "0.1",
        },
    ),
    (
        "conserve_ittiche",
        _I,
        {
            "rest_day": "0.5",
            "holiday": "0.5",
            "night": "0.4",
            "night_shift": "0.18",
            "sunday": "0.1",
        },
    ),
    (
        "avicoli",
        _O,
        {
            "rest_day": "0.65",
            "holiday": "0.65",
            "night": "0.5",
            "night_shift": "0.3",
            "night_holiday": "0.5",
            "saturday_sixth_day": "0.65",
            "sunday": "0.1",
        },
    ),
    (
        "avicoli",
        _I,
        {
            "rest_day": "0.65",
            "holiday": "0.65",
            "night": "0.5",
            "night_shift": "0.3",
            "night_holiday": "0.5",
            "saturday_sixth_day": "0.65",
            "sunday": "0.1",
        },
    ),
]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("subsector", "category", "rates"),
    _ORDINARY,
    ids=[f"{s}-{c.value}" for s, c, _ in _ORDINARY],
)
def test_the_ordinary_premiums(
    subsector: str, category: WorkerCategory, rates: dict[str, str]
) -> None:
    """Every ordinary premium of the column: rest day, holiday, night, shift, Sunday."""
    ccnl, unknown = with_subsector(_CCNL, subsector, category)
    assert not unknown
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    found: dict[str, str] = {}
    for band in supplements.supplement_bands:
        value = band.rate.periods[-1].value
        assert value is not None
        found.setdefault(band.work.value, str(value.normalize()))
    assert found == rates
