"""Tessile-moda artigianato: the increments and tracks of chimica and ceramica.

Stesura of 16 July 2024, art. 67 (p. 90): chimica 6° 17,04, ceramica A
11,36, five biennial increments each; art. 68 (pp. 94-95): three groups of
apprenticeship per sector; apprentices 6 EUR per increment from 2025.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.apprenticeship.models import ApprenticeshipPercentage
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.subsector.rules import with_subsector

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_CCNL = load_ccnl("tessile-moda-artigianato-confartigianato")
_DAY = date(2026, 1, 1)
_CLERKS = "impiegati_amministrativi"


def _in(subsector: str | None, level: str) -> CCNL:
    ccnl, _ = with_subsector(_CCNL, subsector, WorkerCategory.OPERAIO, level_code=level)
    return ccnl


def test_chimica_takes_its_increments_and_tracks() -> None:
    """Five increments, 17.04 at the 6th level; the three chimica groups."""
    ccnl = _in("chimica", "6")
    increments = ccnl.parameters.seniority_increments
    assert increments.maximum_count == 5
    assert increments.amount_by_level["6"].value_at(_DAY) == Decimal("17.04")
    assert [t.name for t in ccnl.apprenticeship] == [
        "gruppo_1_chimica",
        "gruppo_2_chimica",
        "gruppo_3_chimica",
        "impiegati_amministrativi",
    ]


@pytest.mark.parametrize(
    ("subsector", "levels"),
    [
        ("concia", ("3s", "4", "5", "6", "7")),
        ("chimica", None),
        (None, None),
    ],
)
def test_a_track_of_every_sector_may_open_fewer_levels_in_one(
    subsector: str | None, levels: tuple[str, ...] | None
) -> None:
    """Concia clerks from the 3 super; the levels of the track elsewhere."""
    (whole,) = (t for t in _CCNL.apprenticeship if t.name == _CLERKS)
    (found,) = (t for t in _in(subsector, "4").apprenticeship if t.name == _CLERKS)
    assert found.destination_levels == (levels or whole.destination_levels)


def test_ceramica_takes_its_own() -> None:
    """A 11.36; group 1 at 70% in the first semester."""
    ccnl = _in("ceramica", "A")
    increments = ccnl.parameters.seniority_increments
    assert increments.amount_by_level["A"].value_at(_DAY) == Decimal("11.36")
    assert increments.apprentice_amount is not None
    assert increments.apprentice_amount.value_at(_DAY) == Decimal("6.00")
    (first, *_) = ccnl.apprenticeship
    assert isinstance(first, ApprenticeshipPercentage)
    assert (first.name, first.periods[0].percentage) == (
        "gruppo_1_ceramica",
        Decimal("0.70"),
    )


def test_without_a_subsector_the_tessile_rules_hold() -> None:
    """Four increments and the abbigliamento groups."""
    ccnl = _in(None, "6")
    assert ccnl.parameters.seniority_increments.maximum_count == 4
    assert [t.name for t in ccnl.apprenticeship] == [
        "gruppo_1_abb",
        "gruppo_2_abb",
        "gruppo_3_abb",
        "impiegati_amministrativi",
    ]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_balneari_take_their_sickness_and_divisor() -> None:
    """Pubblici esercizi arts. 245, 250: 28% over INPS; operai over 190."""
    fipe = load_ccnl("pubblici-esercizi-fipe-angem")
    operaio, _ = with_subsector(fipe, "stabilimenti_balneari", WorkerCategory.OPERAIO)
    impiegato, _ = with_subsector(
        fipe, "stabilimenti_balneari", WorkerCategory.IMPIEGATO
    )
    diurni, _ = with_subsector(fipe, "alberghi_diurni", WorkerCategory.OPERAIO)
    assert operaio.parameters.hourly_divisor.value_at(_DAY) == 190
    assert impiegato.parameters.hourly_divisor.value_at(_DAY) == 172
    for ccnl in (operaio, diurni):
        assert ccnl.work_rules is not None
        assert ccnl.work_rules.sickness_rules is not None
        assert ccnl.work_rules.sickness_rules.employer_share == Decimal("0.28")
    general, _ = with_subsector(fipe, None, WorkerCategory.OPERAIO)
    assert general.work_rules is not None
    assert general.work_rules.sickness_rules is not None
    assert general.work_rules.sickness_rules.employer_share is None


def test_the_lapidei_take_their_sickness_by_category() -> None:
    """Legno-lapidei art. 49: 45% and 6 days for the lapidei, 34% and 7 days else."""
    legno_lapidei = load_ccnl("legno-lapidei-artigianato-confartigianato")
    lapidei, _ = with_subsector(legno_lapidei, "lapidei", WorkerCategory.OPERAIO)
    legno, _ = with_subsector(legno_lapidei, "legno", WorkerCategory.OPERAIO)
    for ccnl, rate, days in ((lapidei, "0.45", 6), (legno, "0.34", 7)):
        rules = ccnl.work_rules
        assert rules is not None
        operai = rules.sickness_rules_by_category[WorkerCategory.OPERAIO]
        assert operai.carenza_min_days == days
        assert operai.day_bands[1].integration_rate == Decimal(rate)
        assert rules.sickness_rules is not None
        assert rules.sickness_rules.day_bands[1].integration_rate == Decimal(rate)


def test_the_lapidei_take_their_trasferta() -> None:
    """Art. 48 bis: travel hours count for TFR, but the daily allowance does not."""
    legno_lapidei = load_ccnl("legno-lapidei-artigianato-confartigianato")
    lapidei, _ = with_subsector(legno_lapidei, "lapidei", WorkerCategory.OPERAIO)
    legno, _ = with_subsector(legno_lapidei, "legno", WorkerCategory.OPERAIO)
    assert lapidei.work_rules is not None
    assert legno.work_rules is not None
    stone = lapidei.work_rules.travel_allowance
    wood = legno.work_rules.travel_allowance
    assert stone is not None
    assert wood is not None
    assert stone.daily_share is not None
    assert wood.daily_share is not None
    assert (stone.tfr_base, stone.daily_share.mission_from_hours) == (
        "travel_hours",
        Decimal(24),
    )
    assert (wood.tfr_base, wood.daily_share.day_trip_hour_rate) == (
        "whole",
        Decimal("0.15"),
    )
