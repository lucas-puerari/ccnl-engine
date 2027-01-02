"""2024 signed agreement, arts. 105(1)(b) pp. 124-125 and 142(1)(b) pp. 167-168.

The 540 days of the ordinary paid scale comprise 270 at full pay, 90 at
90% and 180 at 50%. With 90 days paid under the reference period, the
scale becomes 45 days full, 15 at 90% and 30 at 50%. A certified illness
shorter than two calendar months is full-pay within the paid period.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.parametrize(
    ("agreement", "level", "march_integration"),
    [
        ("universita-aran", "COLLABORATORE", "1528.12"),
        ("enti-ricerca-aran", "VI", "1555.26"),
    ],
)
def test_90_paid_days_proportion_all_bands(
    agreement: str, level: str, march_integration: str
) -> None:
    """Arts. 105(1)(b), 142(1)(b): 90/540 scales 270/90/180 to 45/15/30.

    January 16 to February 28 has 44 sick days. March 1 is day 45 at
    full pay, March 2-16 are 15 days at 90%, and March 17-30 are 14 at
    50%: (1 + 15*.9 + 14*.5)/30 = 21.5/30 of monthly pay.
    University includes Ateneo after day ten (2008 art. 35(15) p. 29;
    2000 art. 34(8)(a) pp. 51-52): 2132.25 gives rounded segments
    71.08 + 959.51 + 497.53 = 1528.12. Research: 2170.13 * 21.5/30 = 1555.26.
    """
    result = commercio_run(
        SicknessEpisode(
            "s", date(2026, 1, 16), date(2026, 3, 30), prior_worked_days=90
        ),
        ccnl_id=agreement,
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        contract_type=FixedTerm(),
        employment_period=EmploymentPeriod(date(2025, 11, 1)),
    )
    integration = next(
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0_intg")
    )
    assert integration == Decimal(march_integration)


@pytest.mark.parametrize(
    ("agreement", "level", "expected", "prior"),
    [
        ("universita-aran", "COLLABORATORE", "142.15", 30),
        ("enti-ricerca-aran", "VI", "144.68", 30),
        ("universita-aran", "COLLABORATORE", "142.15", None),
        ("enti-ricerca-aran", "VI", "144.68", None),
    ],
)
def test_illness_under_two_months_keeps_full_rate_within_paid_days(
    agreement: str, level: str, expected: str, prior: int | None
) -> None:
    """Arts. 105(1)(b), 142(1)(b): Feb 1-Mar 15 is under two months.

    With only 30 reference work days, 30 days are paid; Feb 1-28 are 28,
    so March 1-2 alone are paid, both at 100%, March 3-15 at zero.
    University, including Ateneo after day ten under 2008 art. 35(15)
    p. 29: 2132.25 * 2/30 = EUR 142.15; 2170.13 * 2/30 = EUR 144.68.
    """
    result = commercio_run(
        SicknessEpisode(
            "s", date(2026, 2, 1), date(2026, 3, 15), prior_worked_days=prior
        ),
        ccnl_id=agreement,
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        contract_type=FixedTerm(),
        employment_period=EmploymentPeriod(date(2025, 11, 1)),
    )
    paid = sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_evt0_intg")),
        Decimal(0),
    )
    assert paid == Decimal(expected)
    if prior is None:
        assert "sickness_fixed_term_prior_work_unknown" in {
            issue.code for issue in result.issues
        }
