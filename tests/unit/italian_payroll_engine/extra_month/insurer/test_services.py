"""The ratei an insurer paid, from the run of the illness to the extra month.

Autoscuole level 4, hired on 1 May 2026, 1509.81 a month.  Sick for the whole
of June: INPS pays 890.47, a fourteenth of it 63.61 for each extra month
(art. 23 D c. 5).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.extra_month.insurer.services import (
    _clause,
)
from italian_payroll_engine.sickness.base.normal.types import CountedIndemnity

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL


def test_the_clause_of_either_insurer() -> None:
    """The sickness clause, the injury one, the maternity one, or none of them."""
    ccnl = load_ccnl("autoscuole-unasca")
    work = ccnl.work_rules
    assert work is not None
    assert work.sickness_rules is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    whole = work.sickness_rules.model_copy(
        update={"counted_indemnity": CountedIndemnity.WHOLE}
    )
    kept = work.insured_absence.model_copy(
        update={"injury": injury.model_copy(update={"extra_months_withheld": False})}
    )

    def of(**changes: object) -> CCNL:
        rules = work.model_copy(update=changes)
        return ccnl.model_copy(update={"work_rules": rules})

    sick = "work_rules.sickness_rules.counted_indemnity"
    hurt = "work_rules.insured_absence.injury.extra_months_withheld"
    assert _clause(of(insured_absence=None)) == sick
    assert _clause(of(insured_absence=kept)) == sick
    assert _clause(of(sickness_rules=None)) == hurt
    assert _clause(of(sickness_rules=whole)) == hurt
    assert _clause(of(sickness_rules=whole, insured_absence=kept)) is None
    assert _clause(of(sickness_rules=None, insured_absence=None)) is None
    none = work.insured_absence.model_copy(update={"injury": None})
    assert _clause(of(sickness_rules=whole, insured_absence=none)) is None
    assert _clause(ccnl.model_copy(update={"work_rules": None})) is None
    maternity = work.insured_absence.maternity
    assert maternity is not None
    leave = none.model_copy(
        update={
            "maternity": maternity.model_copy(update={"extra_months_withheld": True})
        }
    )
    assert _clause(of(sickness_rules=whole, insured_absence=leave)) == (
        "work_rules.insured_absence.maternity.extra_months_withheld"
    )
