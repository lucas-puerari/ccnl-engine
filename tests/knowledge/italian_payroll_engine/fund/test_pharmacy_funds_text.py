"""Private pharmacies, EBIFARM and health fund: arts. 49 and 97, PDF pp. 22 and 33.

CCNL of 7 September 2021.  Art. 97, from 1 July 2023: "0,10 per cento di paga base e
contingenza, per quattordici mensilità", half each.  Art. 49: "13 euro mensili, per
dodici mensilità", "a carico del datore di lavoro", for the permanent workers.  Both are
compulsory, so they are due when the employer states nothing.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import FixedTerm
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    BOTH,
    EMPLOYER,
    RURAL,
    URBAN,
    both,
    pharmacist,
    pharmacy_run,
)


@both("0.77", "0.75")
def test_ebifarm_takes_half_from_each_side(ccnl: str, amount: Decimal) -> None:
    """Level 4: (1,017.02 + 515.40) x 0.05% = 0.77; 1,491.73 in a rural one."""
    result = pharmacy_run(pharmacist(ccnl), 3)
    shares = [
        i.amount for i in result.pay_items if i.item_id.startswith("ebifarm_2026")
    ]

    assert shares == [amount, amount]


@pytest.mark.parametrize(
    "ccnl", [pytest.param(URBAN, marks=BOTH[0]), pytest.param(RURAL, marks=BOTH[1])]
)
def test_the_health_fund_costs_the_employer_thirteen_euro(ccnl: str) -> None:
    """Twelve months: nothing on the thirteenth, and nothing for a fixed term."""
    worker = pharmacist(ccnl)
    thirteenth = PayrollRun.thirteenth(2026, 12)
    runs = (
        pharmacy_run(worker, 3),
        pharmacy_run(worker, 12, run=thirteenth),
        pharmacy_run(replace(worker, contract_type=FixedTerm(renewals=0)), 3),
    )
    paid = [
        sum(
            i.amount
            for i in r.pay_items
            if i.item_id.startswith("fasifar") and i.item_id.endswith("_er")
        )
        for r in runs
    ]

    assert paid == [Decimal("13.00"), Decimal(0), Decimal(0)]


@pytest.mark.parametrize(
    "ccnl", [pytest.param(URBAN, marks=BOTH[0]), pytest.param(RURAL, marks=BOTH[1])]
)
def test_an_employer_that_names_no_fund_pays_none(ccnl: str) -> None:
    """The caller states an empty set; the run has no notice of a default."""
    employer = replace(EMPLOYER, contractual_funds=frozenset())
    result = pharmacy_run(pharmacist(ccnl), 3, employer=employer)

    assert not [i for i in result.pay_items if i.item_id.startswith("ebifarm")]
    assert "contractual_funds_by_default" not in {i.code for i in result.issues}
