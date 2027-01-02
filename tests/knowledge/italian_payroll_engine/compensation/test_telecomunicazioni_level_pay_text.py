"""Telecomunicazioni: apprentices and seniority steps after a promotion.

Coordinated text of the CCNL of 11 November 2025.  Art. 20 c. 12, PDF p. 33:
"Nel primo periodo di apprendistato il lavoratore è inquadrato due livelli [...]
sotto quello di destinazione finale; nel secondo periodo un livello";
graduates "conseguono il livello [...] di destinazione finale decorsi 30 mesi";
with a destination at the third level (B1) they are "inizialmente inquadrati al
secondo livello" (A2).  Monthly pay, January 2026 (p. 154): A2 1,560.50, B2
1,841.94, C1 1,988.73, C2 2,056.60, C3 2,317.44, B1 1,702.98, D1 and C4
2,542.92 with their own element.

Art. 41 cc. 1 and 3, p. 104: a step is worth 23.24 at B1 and 25.56 at C1; "nei
casi di assegnazione a livello retributivo superiore [...] verrà mantenuto
l'importo degli assegni periodici di anzianità in precedenza maturati".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    IndividualElement,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    cents,
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")

_GRADUATE = "professionalizzante_laureati"
_GRADUATE_B1 = "professionalizzante_laureati_terzo_livello"


@pytest.mark.parametrize(
    ("level", "months", "track", "pay"),
    [
        ("B1", 0, None, "1560.50"),
        ("B1", 20, None, "1560.50"),
        ("C1", 0, None, "1702.98"),
        ("C1", 20, None, "1841.94"),
        ("C1", 34, None, "1841.94"),
        ("C4", 0, None, "2056.60"),
        ("C4", 20, None, "2317.44"),
        ("C1", 20, _GRADUATE, "1841.94"),
        ("C1", 34, _GRADUATE, "1988.73"),
        ("B1", 20, _GRADUATE_B1, "1560.50"),
        ("B1", 34, _GRADUATE_B1, "1702.98"),
    ],
)
def test_the_apprentice_is_paid_at_the_level_of_the_period(
    level: str, months: int, track: str | None, pay: str
) -> None:
    """The minimum and the sector element of the level of the period."""
    contract = Apprentice(months_elapsed=months, track=track)
    result = run_tlc(level=level, employment={"contract_type": contract})
    paid = cents(result, "base_salary", "allowance_ERS_SETTORE")

    assert sum(Decimal(a) for a in paid.values()) == Decimal(pay)


def test_prior_training_credit_moves_the_apprentice_across_the_pay_tier() -> None:
    """Art. 20 c. 15 p. 33: qualifying prior training counts in full.

    Seventeen elapsed months plus one eligible month puts C1 in the second
    stage (c. 12): B2 EUR 1841.94 rather than B1 EUR 1702.98 (p. 154).
    """
    result = run_tlc(employment={"contract_type": Apprentice(months_elapsed=17 + 1)})
    assert result.paid_gross == Decimal("1841.94")


def test_merit_award_and_seniority_do_not_absorb_each_other() -> None:
    """Art. 41 c. 4 p. 104: neither seniority nor merit absorbs the other.

    C1 after two years: EUR 1988.73 + one EUR 25.56 step + EUR 20 merit
    = EUR 2034.29. The full merit award is an individual monthly element.
    """
    merit = IndividualElement("merit", Decimal(20))
    result = run_tlc(
        hired=date(2024, 3, 1), employment={"individual_elements": (merit,)}
    )
    assert result.paid_gross == Decimal("2034.29")
    assert cents(result, "seniority") == {"seniority": "25.56"}


def test_the_steps_matured_before_a_promotion_keep_their_amount() -> None:
    """Four steps at B1, 4 x 23.24 = 92.96, kept at C1 (4 x 25.56 = 102.24)."""
    fact = SeniorityFact(
        months=103,
        as_of=date(2026, 1, 1),
        source=SenioritySource.EMPLOYER_RECORDS,
        promotion=SeniorityPromotion(date(2026, 2, 1), "B1"),
    )
    result = run_tlc(hired=date(2017, 6, 1), employment={"seniority": fact})

    assert cents(result, "seniority") == {"seniority": "92.96"}


@pytest.mark.parametrize(
    ("level", "hired", "employer", "months"),
    [
        ("A1", date(2024, 6, 1), {}, 18),
        ("A2", date(2025, 7, 1), {}, 12),
        ("A2", date(2023, 1, 1), {}, 36),
        ("CRM-B1", date(2025, 7, 1), {"subsector": "crm_bpo"}, 12),
    ],
    ids=["first-level", "customer-care", "second-level", "crm-customer-care"],
)
def test_the_run_warns_of_a_passage_to_the_next_level(
    level: str, hired: date, employer: dict[str, str], months: int
) -> None:
    """P. 54, cap. D, 18 and 36 months; pp. 59 and 141, 12 for the customer care."""
    result = run_tlc(8, level=level, hired=hired, employer=employer)
    notices = [str(i) for i in result.issues if i.code == "level_passage_reached"]

    assert any(f"after {months} months" in n for n in notices)
