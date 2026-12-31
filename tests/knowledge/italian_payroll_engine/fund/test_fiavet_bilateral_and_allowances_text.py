"""Fiavet wages and bilateral funds: signed 2019 and 2024 renewal.

Renewal PDF p. 12, art. 22: each side pays 0.20% of wage and contingency;
if omitted, 0.60% non-absorbable on fourteen payments. Art. 161 pp. 29-30:
optional EST for an initial term over three months, idle months recovered.
2019 Art. 140 p. 56: EUR 75 A and 70 B absorbable. Art. 159 pp. 61-62:
"cinque per cento della paga base tabellare conglobata" for responsible cashiers.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import FixedTerm, IndividualElement
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


@pytest.mark.parametrize(
    ("kind", "month", "due"),
    [("regular", 3, "3.28"), ("thirteenth", 12, "3.36")],
    ids=["ordinary", "extra-month"],
)
def test_bilateral_fund_each_side_contributes_two_per_thousand(
    kind: str, month: int, due: str
) -> None:
    """0.002 x 1640.69 in March; 0.002 x 1680.69 in December."""
    result = run(
        kind,
        month,
        ccnl=_AGREEMENT,
        employer={"contractual_funds": frozenset({"ebnt", "fondo_est"})},
    )
    for side in ("emp", "er"):
        assert amount(result, f"ebnt_2026-{month:02}-{kind}_{side}") == Decimal(due)


@pytest.mark.parametrize(
    ("kind", "month", "due", "tfr"),
    [("regular", 3, "9.84", "114.00"), ("thirteenth", 12, "10.08", "116.78")],
    ids=["ordinary", "extra-month"],
)
def test_omitted_bilateral_contribution_becomes_regular_pay(
    kind: str, month: int, due: str, tfr: str
) -> None:
    """March: 1640.69 x .006 = 9.84, in the TFR base; December likewise."""
    result = run(
        kind,
        month,
        ccnl=_AGREEMENT,
        employer={"contractual_funds": frozenset({"fondo_est"})},
    )
    assert amount(result, f"allowance_ebnt_element_2026-{month:02}-{kind}") == Decimal(
        due
    )
    assert amount(result, f"tfr_2026-{month:02}-{kind}") == Decimal(tfr)
    assert not any(i.item_id.startswith("ebnt_") for i in result.pay_items)


@pytest.mark.parametrize(
    ("level", "due"), [("QA", "75"), ("QB", "70")], ids=["qa", "qb"]
)
def test_quadri_allowance_and_absorption_only_in_paid_months(
    level: str, due: str
) -> None:
    """EUR 100 paid twelve times absorbs the allowance only on those payslips."""
    worker = {
        "level_code": level,
        "individual_elements": (
            IndividualElement("superminimo", Decimal(100), extra_months=False),
        ),
    }
    march = run("regular", 3, ccnl=_AGREEMENT, employment=worker)
    christmas = run("thirteenth", 12, ccnl=_AGREEMENT, employment=worker)
    assert amount(march, "allowance_superminimo_2026-03-regular") == Decimal(
        100
    ) - Decimal(due)
    assert amount(
        christmas, "allowance_IND_FUNZIONE_QUADRI_EXTRA_MONTHS_2026-12-thirteenth"
    ) == Decimal(due)


def test_cashier_allowance_only_uses_the_bundled_minimum() -> None:
    """A responsible cashier receives 1640.69 x .05 = 82.03 even with extra pay."""
    person = {"individual_elements": (IndividualElement("superminimo", Decimal(100)),)}
    plain = run("regular", 3, ccnl=_AGREEMENT, employment=person)
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        employment=person | {"roles": frozenset({"cassiere"})},
    )
    assert result.period_gross - plain.period_gross == Decimal("82.03")


@pytest.mark.parametrize(
    ("term", "opt_in", "expected"),
    [
        (date(2026, 9, 30), True, [Decimal(10), Decimal(38)]),
        (date(2026, 9, 30), False, []),
        (date(2026, 8, 31), True, []),
    ],
    ids=["enrolled", "no-request", "exactly-three-months"],
)
def test_fixed_term_est_recovers_full_unworked_months(
    term: date, opt_in: bool, expected: list[Decimal]
) -> None:
    """At September termination: employer 10, worker 2 + 3 x 12 = 38."""
    result = run(
        "regular",
        term.month,
        ccnl=_AGREEMENT,
        hired=date(2026, 6, 1),
        ended=term,
        employer={"contractual_funds": frozenset({"ebnt", "fondo_est"})},
        employment={
            "contract_type": FixedTerm(renewals=0, term_ends_on=term),
            "fund_opt_ins": frozenset({"fondo_est"}) if opt_in else frozenset(),
        },
    )
    assert (
        sorted(
            i.amount
            for i in result.pay_items
            if i.item_id.startswith("fondo_est_")
            and not i.item_id.endswith("solidarity")
        )
        == expected
    )
