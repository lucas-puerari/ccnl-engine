"""Absence rules of a worker category (Comunicazione artigianato art. 60)."""

from __future__ import annotations

import pytest

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.inputs import Permanent
from ccnl_engine.sickness.variant.rules import with_sickness_variant

_BY_26, _BY_HOUR = DailyDivisorMethod.BY_26, DailyDivisorMethod.BY_HOURLY


@pytest.mark.parametrize(
    ("ccnl_id", "category", "method"),
    [
        ("comunicazione-artigianato-confartigianato", WorkerCategory.OPERAIO, _BY_HOUR),
        ("comunicazione-artigianato-confartigianato", WorkerCategory.IMPIEGATO, _BY_26),
        ("comunicazione-artigianato-confartigianato", None, _BY_26),
        ("pulizia-artigianato-confartigianato", WorkerCategory.OPERAIO, _BY_26),
    ],
)
def test_the_absence_of_the_category(
    ccnl_id: str, category: WorkerCategory | None, method: DailyDivisorMethod
) -> None:
    """The operai by the hour; the others, and the other CCNLs, as they were."""
    ccnl = with_sickness_variant(load_ccnl(ccnl_id), category, Permanent())

    assert ccnl.work_rules is not None
    assert ccnl.work_rules.absence_rules is not None
    assert ccnl.work_rules.absence_rules.daily_divisor_method is method


def test_a_contract_without_work_rules_is_unchanged() -> None:
    """Nothing to replace."""
    ccnl = load_ccnl("comunicazione-artigianato-confartigianato")
    bare = ccnl.model_copy(update={"work_rules": None})

    assert with_sickness_variant(bare, WorkerCategory.OPERAIO, Permanent()) is bare
