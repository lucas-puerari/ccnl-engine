"""Overtime bands of ABI, operai agricoli and artisan metalworkers.

ABI coordinated signed text, PDF p. 273 art. 115(3): ordinary rest-day work
is paid at the hourly rate plus 25%. Art. 117(12), p. 277, gives 30% only
to the daytime guarding duty; its duty-specific band is tested separately.
Other texts:
operai agricoli Art. 43 (FLAI, sha256
49ae5803f2081985a0e1a10f64e9019e1b999e808da9d3681eaab24c3dee674c), area
meccanica artigianato Art. 22 (EBNA, sha256
f8cd3c42582324aa4484bb2bb9465a5a0a442467aae64e3ea3a1c57e089f3151).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.subsector.rules import with_subsector

#: Art. 17 of the operai agricoli: the kinds of the part-time hours at 15%.
_PART_TIME = dict.fromkeys(
    (
        "supplementare",
        "elastica_collocazione",
        "elastica_collocazione_breve_preavviso",
        "elastica_aumento",
        "elastica_aumento_breve_preavviso",
    ),
    "0.15",
)


def _bands(slug: str, subsector: str | None = None) -> dict[str, Decimal]:
    ccnl = load_ccnl(slug)
    if subsector is not None:
        ccnl, missing = with_subsector(ccnl, subsector, WorkerCategory.OPERAIO)
        assert not missing
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    return {
        kind.value: Decimal(str(b.rate.periods[-1].value))
        for b in rules.time_supplements.overtime_bands
        for kind in b.applies_to_kinds
        if b.hour_threshold_per_day is None
        and b.hour_threshold_per_week is None
        and b.role is None
        and b.rate.periods[-1].value
    }


@pytest.mark.parametrize(
    ("slug", "subsector", "expected"),
    [
        (
            "bancari-abi",
            None,
            {
                "weekday": "0.25",
                "saturday": "0.30",
                "night": "0.55",
                "night_holiday": "0.65",
                "holiday": "0.30",
                "rest_day": "0.25",
            },
        ),
        (
            "operai-agricoli-florovivaisti",
            "agricoli",
            {
                "weekday": "0.25",
                "night": "0.40",
                "holiday": "0.40",
                "night_holiday": "0.45",
                "sunday": "0.40",
                "night_sunday": "0.45",
                **_PART_TIME,
            },
        ),
        (
            "operai-agricoli-florovivaisti",
            "florovivaisti",
            {
                "weekday": "0.29",
                "night": "0.48",
                "holiday": "0.50",
                "night_holiday": "0.55",
                "sunday": "0.50",
                "night_sunday": "0.55",
                **_PART_TIME,
            },
        ),
        (
            "metalmeccanico-artigianato",
            None,
            {
                "weekday": "0.25",
                "night": "0.55",
                "holiday": "0.45",
                "night_holiday": "0.55",
                "saturday": "0.25",
                "sunday": "0.45",
                "supplementare": "0.10",
                "elastica_collocazione": "0.10",
                "elastica_aumento": "0.10",
                "plurisettimanale": "0.10",
            },
        ),
    ],
)
def test_bands_of_the_text(
    slug: str, subsector: str | None, expected: dict[str, str]
) -> None:
    """Each selected sub-sector band is the rate its article prints."""
    assert _bands(slug, subsector) == {k: Decimal(v) for k, v in expected.items()}


@pytest.mark.census("metalmeccanico-artigianato")
def test_artisan_saturday_overtime_doubles_after_three_hours() -> None:
    """Area Meccanica (2021 text, PDF p. 84): 25% for the first 3 hours, 50% after."""
    rules = load_ccnl("metalmeccanico-artigianato").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    saturday = {
        b.hour_threshold_per_day: b.rate.periods[-1].value
        for b in rules.time_supplements.overtime_bands
        if "saturday" in b.applies_to_kinds and "5" in b.levels
    }

    assert saturday == {None: Decimal("0.25"), 3: Decimal("0.50")}
