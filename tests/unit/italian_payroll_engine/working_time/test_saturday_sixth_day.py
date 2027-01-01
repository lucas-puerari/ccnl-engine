"""Ordinary work on Saturday or the sixth day (Alimentari art. 31).

FLAI text of the CCNL 2023-2027 (sha256
11792ad3df71999684bae85fea8aaf1e3d492d477043eecc78545b5f41db842c):
birra e malto row 10, "Lavoro effettuato il sabato o il sesto giorno",
50% for both columns (PDF p. 89); avicoli row 5, 65% (PDF p. 92).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.inputs import HolidayWorkEvent, HolidayWorkKind
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from italian_payroll_engine.working_time.supplement.models import SupplementWork
from italian_payroll_engine.working_time.supplement.policies import work_of

_CCNL = load_ccnl("alimentari-federalimentare")


def test_the_event_kind_selects_the_saturday_work() -> None:
    """The hours declared as Saturday or sixth day select its bands."""
    event = HolidayWorkEvent(
        date(2026, 3, 7), hours=Decimal(8), kind=HolidayWorkKind.SATURDAY_SIXTH_DAY
    )

    assert work_of(event) is SupplementWork.SATURDAY_SIXTH_DAY


def _saturday_rates(subsector: str, category: WorkerCategory) -> list[Decimal]:
    ccnl, unknown = with_subsector(_CCNL, subsector, category)
    assert not unknown
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    return [
        band.rate.value_at(date(2026, 3, 1))
        for band in supplements.supplement_bands
        if band.work is SupplementWork.SATURDAY_SIXTH_DAY
    ]


@pytest.mark.parametrize(
    ("subsector", "category", "rates"),
    [
        ("birra_malto", WorkerCategory.OPERAIO, [Decimal("0.50")]),
        ("birra_malto", WorkerCategory.IMPIEGATO, [Decimal("0.50")]),
        ("avicoli", WorkerCategory.OPERAIO, [Decimal("0.65")]),
        ("carni", WorkerCategory.OPERAIO, []),
    ],
)
def test_the_tables_that_print_a_saturday_row(
    subsector: str, category: WorkerCategory, rates: list[Decimal]
) -> None:
    """Only birra e malto and avicoli print a Saturday or sixth-day row."""
    assert _saturday_rates(subsector, category) == rates


@pytest.mark.parametrize(
    ("ccnl_id", "code", "rate"),
    [
        ("chimica-farmaceutica-federchimica", "CHIM_SABATO", Decimal("0.10")),
        ("edilizia-ance", "ANCE_SABATO_SEI_GIORNI", Decimal("0.08")),
    ],
)
def test_saturday_of_a_four_or_six_day_week(
    ccnl_id: str, code: str, rate: Decimal
) -> None:
    """Chimica art. 9 point 10 (10%), Edilizia ANCE art. 5 (8%)."""
    ccnl = load_ccnl(ccnl_id)
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    (band,) = (b for b in supplements.supplement_bands if b.code == code)

    assert band.work is SupplementWork.SATURDAY_SIXTH_DAY
    assert band.rate.value_at(date(2026, 3, 1)) == rate


def _day_shift_rates(subsector: str, category: WorkerCategory) -> list[Decimal]:
    ccnl, unknown = with_subsector(_CCNL, subsector, category)
    assert not unknown
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    return [
        band.rate.value_at(date(2026, 3, 1))
        for band in supplements.supplement_bands
        if band.work is SupplementWork.DAY_SHIFT
    ]


@pytest.mark.parametrize(
    ("subsector", "rates"),
    [("alimenti_zootecnici", [Decimal("0.05")]), ("carni", []), ("dolciari", [])],
)
def test_the_day_shifts_of_the_zootecnici(subsector: str, rates: list[Decimal]) -> None:
    """Art. 31, terza nota a verbale (PDF p. 86): 5% on the day shifts.

    Only the two day shifts of three continuous alternating shifts of the
    alimenti zootecnici.
    """
    assert _day_shift_rates(subsector, WorkerCategory.OPERAIO) == rates


def test_the_chimica_saturday_is_every_workers() -> None:
    """Art. 9 point 10 names a week of 4 or 6 days, no shift pattern."""
    ccnl = load_ccnl("chimica-farmaceutica-federchimica")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    (band,) = (
        b
        for b in ccnl.work_rules.time_supplements.supplement_bands
        if b.code == "CHIM_SABATO"
    )
    assert band.role is None
