"""Industria turistica: the elemento di garanzia retributiva.

Renewal of 21 December 2024, art. 24, pp. 16-17 (scan, OCR checked on the page
image): "nel caso in cui non venga definito un accordo entro 6 mesi dalla
presentazione della piattaforma integrativa [...] una somma lorda una tantum";
"con la retribuzione relativa al settimo mese dalla presentazione della
piattaforma"; A 186, B 158, C 140, D 112; "Per i lavoratori a tempo parziale
[...] in proporzione"; "Ove l'azienda intenda erogare l'elemento di garanzia in
forma di welfare, ciò potrà avvenire previa adesione del singolo lavoratore".

A platform of 10 March 2026 falls due in October 2026.  The reference period
is read as the calendar year before: hired on 1 July 2025, six twelfths.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from tests.knowledge.italian_payroll_engine.federturismo_cases import run

pytestmark = pytest.mark.census("industria-turistica-federturismo")


def _paid(
    month: int = 10,
    *,
    level: str = "C2",
    hired: date = date(2020, 1, 1),
    subsector: str = "strutture_alberghiere",
    employment: dict[str, object] | None = None,
    above: str = "0",
    **employer: object,
) -> dict[str, str]:
    result = run(
        month,
        subsector,
        hired=hired,
        employment={"level_code": level, **(employment or {})},
        employer={
            "platform_presented_on": date(2026, 3, 10),
            "second_level_premium": False,
            "second_level_elements": (),
            "contractual_funds": frozenset({"ebit", "fontur", "quas"}),
            **employer,
        },
        prior_year=PriorYearTaxFacts(
            pay_above_ccnl=Decimal(above), unpaid_absence_days=0
        ),
    )
    return {
        e.entry_id.split("_")[0]: str(e.amount)
        for e in result.ledger_entries
        if e.entry_id.endswith("_evt0")
    }


@pytest.mark.parametrize(
    ("level", "amount"),
    [
        ("A1", "186.00"),
        ("A2", "186.00"),
        ("B1", "158.00"),
        ("B2", "158.00"),
        ("C1", "140.00"),
        ("C3", "140.00"),
        ("D1", "112.00"),
        ("D2", "112.00"),
    ],
)
def test_the_amount_of_the_area(level: str, amount: str) -> None:
    """In cash in October, seven months after March."""
    assert _paid(level=level) == {"cash": amount}


@pytest.mark.parametrize("month", [9, 11])
def test_it_is_paid_once_in_the_seventh_month(month: int) -> None:
    """Nothing in the months around October."""
    assert _paid(month) == {}


def test_a_firm_that_received_no_platform_owes_nothing() -> None:
    """The clause starts from the platform."""
    assert _paid(platform_presented_on=None) == {}


@pytest.mark.parametrize(
    "options", [{"seasonal_business": "seasonal"}, {"seasonal_business": "ordinary"}]
)
def test_a_seasonal_firm_owes_it_too(options: dict[str, str]) -> None:
    """Art. 23 keeps the seasonal firms out of the premio, art. 24 does not."""
    assert _paid(options=options) == {"cash": "140.00"}


def test_the_service_and_the_hours_share_it() -> None:
    """Six months of 2025, then half of the hours."""
    half: dict[str, object] = {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }
    assert _paid(hired=date(2025, 7, 1)) == {"cash": "70.00"}
    assert _paid(employment=half) == {"cash": "70.00"}


def test_an_agreement_or_pay_above_the_ccnl_closes_it() -> None:
    """Owed to who had the pay of the CCNL alone, ten euro a month closes it."""
    assert _paid(second_level_premium=True) == {}
    assert _paid(above="120") == {}


@pytest.mark.parametrize(
    ("choice", "paid"), [("welfare", {"ncb": "140.00"}), ("not_due", {})]
)
def test_the_choices_of_the_employer(choice: str, paid: dict[str, str]) -> None:
    """The same sum in welfare; nothing from a firm in difficulty."""
    assert _paid(options={"guarantee_element": choice}) == paid
