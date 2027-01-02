"""The closed list of the TFR base: steps, extra months, Sundays, cohorts.

Servizi ambientali, level C1, step 20.92: 3.5 steps are 73.22.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.severance.base.models import ListedTfrBase
from italian_payroll_engine.severance.base.rules import (
    extra_months_outside_tfr,
    listed_base,
    seniority_outside_tfr,
    sunday_holidays_outside_tfr,
    with_cohort_base,
)
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.tfr.models import SupplementTfr
from tests.unit.italian_payroll_engine.builders import TEST_PROV

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_D = Decimal
_DAY = date(2026, 3, 1)
_LISTED = load_ccnl("igiene-ambientale-utilitalia")
_SILENT = load_ccnl("commercio-confcommercio")
_EMPTY = _SILENT.model_copy(update={"work_rules": None})


@pytest.mark.parametrize("ccnl", [_SILENT, _EMPTY], ids=["no_list", "no_rules"])
def test_without_a_list_nothing_is_out(ccnl: CCNL) -> None:
    """Every other agreement keeps the whole base."""
    assert listed_base(ccnl) is None
    assert extra_months_outside_tfr(ccnl) == ()
    assert sunday_holidays_outside_tfr(ccnl) is False
    assert seniority_outside_tfr(ccnl, "4", _D(100), _DAY) == 0


def test_the_list_of_the_agreement() -> None:
    """The 13th, 3.5 steps and the Sunday holidays."""
    assert extra_months_outside_tfr(_LISTED) == (ExtraMonthKind.THIRTEENTH,)
    assert sunday_holidays_outside_tfr(_LISTED) is True


@pytest.mark.parametrize(
    ("seniority", "left_out"),
    [("69.73", "69.73"), ("73.22", "73.22"), ("73.23", "73.22"), ("97.63", "73.22")],
    ids=["below", "at", "above", "well_above"],
)
def test_the_first_steps_are_out(seniority: str, left_out: str) -> None:
    """At most the value of 3.5 steps, as a share of the seniority."""
    monthly = _D(seniority)
    share = seniority_outside_tfr(_LISTED, "C1", monthly, _DAY)
    assert round(share * monthly, 6) == _D(left_out)


@pytest.mark.parametrize(
    ("level", "seniority"), [("C1", "0"), ("none", "50")], ids=["no_step", "no_level"]
)
def test_no_share_without_a_step(level: str, seniority: str) -> None:
    """A worker without seniority, and a level without a step."""
    assert seniority_outside_tfr(_LISTED, level, _D(seniority), _DAY) == 0


def test_a_list_that_only_names_the_sundays() -> None:
    """The defaults leave nothing out."""
    base = ListedTfrBase.model_validate({"provenance": TEST_PROV})
    assert not base.extra_months_out
    assert base.steps_out == 0
    assert base.sunday_holidays is True
    with pytest.raises(ValidationError):
        ListedTfrBase.model_validate({"steps_out": -1, "provenance": TEST_PROV})


def test_the_list_of_a_cohort_sets_its_supplements_and_notice() -> None:
    """The staff of 30 April 2008: premiums and notice in the base."""
    work = present(_LISTED.work_rules)
    own = present(work.hire_cohorts[-1].tfr_base)
    changed = work.model_copy(update=with_cohort_base(work, own))
    assert changed.tfr_base is own
    assert present(changed.supplement_tfr).premiums is SupplementTfr.INCLUDED
    assert present(work.notice).tfr_base is False
    assert present(changed.notice).tfr_base is True
    assert present(changed.notice).bands == present(work.notice).bands


def test_a_cohort_without_notice_rules() -> None:
    """Nothing to change in rules the agreement does not have."""
    work = present(_LISTED.work_rules)
    own = present(work.hire_cohorts[-1].tfr_base)
    bare = work.model_copy(update={"notice": None})
    assert with_cohort_base(bare, own)["notice"] is None
