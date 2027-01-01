"""Vetro art. 20: a fixed amount per night shift besides the percentage.

CNEL 192160 p. 88: "a partire dal 1° settembre 2022 l'importo passerà a Euro
6,50; a partire dal 1° gennaio 2025 l'importo passerà a Euro 7,50"; the
lampade e display (chapter XVII, p. 189): 4,50 and 5,50 on the same dates.
Two night shifts in June 2026: 15,00 in the general sectors, 11,00 in the
lampade e display, on top of the night-shift percentage.  The daily quota of
an absence is the monthly pay over 26 (maintainer decision of 2026-12-06);
art. 28 of the lampade e display: "Per i lavoratori di cui al gruppo 1) e
2) per determinare la quota giornaliera dello stipendio mensile si divide lo
stipendio stesso per 25": one day of unpaid absence of LD_C (impiegato),
June 2026, is 1.939,82 / 25 = 77,59.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_VETRO = "vetro-meccanizzato-assovetro"


def test_the_daily_quota_is_one_twenty_sixth() -> None:
    """No CCNL quota of an absence: 1/26 by maintainer decision."""
    work = load_ccnl(_VETRO).work_rules
    assert work is not None
    assert work.absence_rules is not None
    assert work.absence_rules.daily_divisor_method == "by_26"


@pytest.mark.parametrize(
    ("day", "general", "lampade"),
    [
        (date(2022, 8, 31), "5.50", "3.50"),
        (date(2022, 9, 1), "6.50", "4.50"),
        (date(2025, 1, 1), "7.50", "5.50"),
    ],
)
def test_the_amounts_of_each_date(day: date, general: str, lampade: str) -> None:
    """5,50 / 6,50 / 7,50 and 3,50 / 4,50 / 5,50."""
    work = load_ccnl(_VETRO).work_rules
    assert work is not None
    assert work.time_supplements is not None
    own = work.subsector_rules["lampade_display"].time_supplements
    assert own is not None
    for bands, value in ((work.time_supplements, general), (own, lampade)):
        (band,) = [b for b in bands.supplement_bands if b.code == "U_NIGHT_SHIFT_FIXED"]
        assert (band.added, band.per_shift) == (True, True)
        assert band.rate.value_at(day) == Decimal(value)


@pytest.mark.parametrize(
    ("subsector", "category", "method"),
    [
        ("lampade_display", WorkerCategory.QUADRO, "by_25"),
        ("lampade_display", WorkerCategory.IMPIEGATO, "by_25"),
        ("lampade_display", WorkerCategory.OPERAIO, "by_26"),
        ("lampade_display", None, "by_26"),
        ("soffio", WorkerCategory.IMPIEGATO, "by_26"),
        (None, WorkerCategory.IMPIEGATO, "by_26"),
    ],
)
def test_only_the_lampade_groups_1_and_2_divide_by_25(
    subsector: str | None, category: WorkerCategory | None, method: str
) -> None:
    """Quadri and impiegati of the lampade e display 1/25, the others 1/26."""
    ccnl, _ = with_subsector(load_ccnl(_VETRO), subsector, category)
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.absence_rules is not None
    assert ccnl.work_rules.absence_rules.daily_divisor_method == method
