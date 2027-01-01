"""Dual apprenticeship passes service and worker category to its pay level."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _contract_chain
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice


def test_first_level_apprentice_keeps_service_gated_category_element() -> None:
    """Food 3A: 160 work hours, base 1746.84 x .55 = 960.76.

    Contingenza 525.83 x .55 = 289.21 and EDR 10.33 x .55 = 5.68.
    IAR 95.26 x .55 = 52.39, after twelve months; operai have no IAR TFR.
    """
    ccnl = load_ccnl("alimentari-federalimentare")
    level = ccnl.level_by_code("3A")
    allowances = tuple(
        a.model_copy(
            update={
                "service_months_threshold": 12,
                "tfr_excluded_categories": (WorkerCategory.OPERAIO,),
            }
        )
        if a.code == "IAR"
        else a
        for a in level.fixed_allowances
    )
    level = level.model_copy(update={"fixed_allowances": allowances})
    ccnl = ccnl.model_copy(
        update={
            "levels": tuple(
                level if item.code == "3A" else item for item in ccnl.levels
            )
        }
    )
    apprentice = Apprentice(
        9,
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
        track="qualifica",
        school_year=2,
        hours=DualHours(Decimal(0), Decimal(0), Decimal(160)),
    )
    chain, scaling = _contract_chain(
        ccnl,
        ccnl.level_by_code("3"),
        apprentice,
        date(2026, 6, 1),
        seniority_months=24,
        increment_months=0,
        roles=frozenset(),
        worker_category=WorkerCategory.OPERAIO,
        hired_on=None,
    )
    assert scaling is None
    assert (
        chain.base,
        chain.seniority,
        tuple((a.code, v, a.tfr_relevant) for a, v in chain.allowances),
        chain.limitations,
    ) == (
        Decimal("960.76"),
        Decimal(0),
        (
            ("CONTINGENZA", Decimal("289.21"), True),
            ("EDR", Decimal("5.68"), True),
            ("IAR", Decimal("52.39"), False),
            ("MANCATA_CONTRATTAZIONE", Decimal(0), False),
        ),
        (),
    )
