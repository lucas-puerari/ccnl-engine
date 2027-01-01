"""The payslip column each pay item of a run stands in."""

from __future__ import annotations

from italian_payroll_engine.pay_item.voce.rules import VoceSide
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
)


def test_each_item_stands_in_the_column_of_its_kind() -> None:
    """Pay is a competenza, a withholding a trattenuta, the rest the employer's."""
    sides = {item.kind: item.side for item in commercio_run().pay_items}

    assert sides["base_salary_earning"] is VoceSide.EARNING
    assert sides["employee_withholding_item"] is VoceSide.DEDUCTION
    assert sides["employer_contribution_item"] is VoceSide.EMPLOYER
    assert sides["tfr_accrual_item"] is VoceSide.EMPLOYER
