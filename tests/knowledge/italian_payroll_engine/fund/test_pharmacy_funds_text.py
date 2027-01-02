"""Private pharmacies, EBIFARM and health fund: arts. 49 and 97, PDF pp. 22 and 33.

CCNL of 7 September 2021.  Art. 97, from 1 July 2023: "0,10 per cento di paga base e
contingenza, per quattordici mensilità", half each.  Art. 49: "13 euro mensili, per
dodici mensilità", "a carico del datore di lavoro", for the permanent workers.  Both are
compulsory, so they are due when the employer states nothing.  A firm that does not pay
them owes an element on 14 months: 25.00 (art. 49), and the share of EBIFARM "maggiorato
del 10%", 0.11% (art. 97).
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import FixedTerm, WeeklyHours
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    BOTH,
    EMPLOYER,
    RURAL,
    URBAN,
    both,
    pharmacist,
    pharmacy_run,
    total,
)

_NO_FUND = replace(EMPLOYER, contractual_funds=frozenset())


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
    result = pharmacy_run(pharmacist(ccnl), 3, employer=_NO_FUND)

    assert not [
        i for i in result.pay_items if i.item_id.startswith(("ebifarm", "fasifar"))
    ]
    assert "contractual_funds_by_default" not in {i.code for i in result.issues}


@both("25.00", "25.00")
@pytest.mark.parametrize("kind", ["regular", "thirteenth", "fourteenth"])
def test_an_unpaid_health_fund_is_owed_to_the_worker(
    ccnl: str, amount: Decimal, kind: str
) -> None:
    """Art. 49 (p. 22): "euro 25 lordi, da corrispondere per 14 mensilità"."""
    run = {
        "regular": PayrollRun.regular(2026, 6),
        "thirteenth": PayrollRun.thirteenth(2026, 6),
        "fourteenth": PayrollRun.fourteenth(2026, 6),
    }[kind]
    paid, unpaid = (
        pharmacy_run(pharmacist(ccnl), 6, run=run, employer=employer)
        for employer in (EMPLOYER, _NO_FUND)
    )

    assert total(paid, "allowance_fasifar_element") == 0
    assert total(unpaid, "allowance_fasifar_element") == amount


@both("25.00", "25.00")
def test_the_element_of_the_health_fund_is_for_who_has_the_fund(
    ccnl: str, amount: Decimal
) -> None:
    """Whole for a part-timer, the text printing one sum; none for a fixed term."""
    worker = pharmacist(ccnl)
    half = replace(
        worker,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    fixed = replace(worker, contract_type=FixedTerm(renewals=0))
    sums = [
        total(pharmacy_run(w, 3, employer=_NO_FUND), "allowance_fasifar_element")
        for w in (half, fixed)
    ]

    assert sums == [amount, 0]


@both("1.69", "1.64")
def test_an_unpaid_ebifarm_is_owed_to_the_worker(ccnl: str, amount: Decimal) -> None:
    """Art. 97 (p. 33): 1,532.42 x 0.10% x 1.10 = 1.69, and 1,491.73 in a rural one.

    The other fund, which the employer names, leaves no element.
    """
    employer = replace(EMPLOYER, contractual_funds=frozenset({"fasifar"}))
    result = pharmacy_run(pharmacist(ccnl), 3, employer=employer)

    assert total(result, "allowance_ebifarm_element") == amount
    assert total(result, "allowance_fasifar_element") == 0


@both("1569.44", "1528.70")
def test_the_elements_are_pay(ccnl: str, amount: Decimal) -> None:
    """Art. 49: "rientra nella retribuzione contrattuale"; 1,542.75 + 25.00 + 1.69."""
    result = pharmacy_run(pharmacist(ccnl), 3, employer=_NO_FUND)
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")

    assert result.period_gross == tfr.inputs["base"] == amount
