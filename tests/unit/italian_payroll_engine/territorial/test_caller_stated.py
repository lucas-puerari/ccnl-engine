"""The notice of the provincial elements the employer states.

Roma: no signed document read gives the ITS of the operai or the premio di
produzione of the impiegati.  A run in Roma that does not state them is
noticed, without blocking; one that states them, or a run elsewhere or
without a province, is not.  Catania leaves the mensa to the employer too,
which the employer states with the code 'mensa'.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.employment.fact.province.validators import (
    caller_stated_issue,
)
from italian_payroll_engine.period.services import bundled_repository

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_a_worker_of_no_known_category_is_told_of_every_element() -> None:
    """Without the category both the ITS and the premio are named."""
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=SimpleNamespace(
                meta=SimpleNamespace(territorial_family="edilizia-industria")
            )
        ),
        request=SimpleNamespace(
            work_province="IT-RM",
            employer=SimpleNamespace(second_level_elements=()),
        ),
        worker_category=None,
        repo=bundled_repository(),
    )
    issue = caller_stated_issue(cast("RunContext", ctx))

    assert issue is not None
    assert "of its, premio_produzione:" in issue.message
