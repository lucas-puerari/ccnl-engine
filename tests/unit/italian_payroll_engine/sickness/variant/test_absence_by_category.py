"""Absence rules of a worker category (Comunicazione artigianato art. 60)."""

from __future__ import annotations

import pytest

from italian_payroll_engine.absence.models import AbsenceRules, DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.working_time.subsector.rules import with_subsector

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


@pytest.mark.parametrize(
    ("subsector", "category", "method"),
    [
        ("pmi", WorkerCategory.OPERAIO, DailyDivisorMethod.BY_25),
        ("pmi", WorkerCategory.IMPIEGATO, _BY_26),
        ("ict", WorkerCategory.OPERAIO, _BY_HOUR),
    ],
)
def test_the_sub_sector_wins_over_the_ccnl(
    subsector: str, category: WorkerCategory, method: DailyDivisorMethod
) -> None:
    """A sub-sector with an absence of the operai keeps it, for them alone."""
    ccnl = load_ccnl("comunicazione-artigianato-confartigianato")
    assert ccnl.work_rules is not None
    work = ccnl.work_rules
    own = AbsenceRules(daily_divisor_method=DailyDivisorMethod.BY_25)
    ict = work.subsector_rules["ict"]
    pmi = ict.model_copy(
        update={"absence_rules_by_category": {WorkerCategory.OPERAIO: own}}
    )
    ccnl = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={"subsector_rules": {"pmi": pmi, "ict": ict}}
            )
        }
    )

    ccnl, _ = with_subsector(ccnl, subsector, category)
    found = with_sickness_variant(ccnl, category, Permanent()).work_rules

    assert found is not None
    assert found.absence_rules is not None
    assert found.absence_rules.daily_divisor_method is method
