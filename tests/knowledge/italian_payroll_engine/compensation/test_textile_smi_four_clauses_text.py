"""Signed 2022 pp. 93, 144, 165-166, 199-201; renewal p. 37.

For 2026 the national ERN is EUR 1469.68 at 1, EUR 1760.02 at 2,
and EUR 1853.17 at 3. The photogravure-only old ERN expires in March
2024 (2022 p. 175). The level 2 CAD grade lasts two years, then the
next photogravure grade is 3 (EUR 93.15 more per month); the first-hire
level 1 grade lasts at most twelve months, then 2 (EUR 290.34 more).
The hunting first-hire salary note referenced on p. 144 is not printed:
pay level 2 from day one, a worker-favourable declared reading.

The home worker's designated representative receives 16 hours under
p. 201. For a qualified worker treated as general level 3 (declared
reading; the specific photogravure CAD qualification is level 2),
16 * 1853.17 / 173 * (1 + 0.0413) = EUR 178.47. The 4.13% minimum
is printed at art. 88(b), p. 93. The p. 200 substitute of 22% adds
EUR 39.26; the same substitute applies to other tariff minutes too.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.compensation import (
    test_textile_smi_category_rows_text,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_base = test_textile_smi_category_rows_text._base

pytestmark = pytest.mark.census("tessile-smi")


def test_photo_cad_transition() -> None:
    """2022 p. 166: two years at 2, then the next photogravure grade 3."""
    role = frozenset({"photo_cad_qualified"})
    assert _base("2", role, date(2024, 4, 1)) == Decimal("1760.02")
    assert _base("2", role, date(2024, 3, 1)) == Decimal("1853.17")
    assert _base("2", frozenset(), date(2024, 3, 1)) == Decimal("1760.02")


def test_photo_first_hire_transition() -> None:
    """2022 p. 166: first-hire simple work ends at level 1 after 12 months."""
    role = frozenset({"photo_first_hire_simple"})
    assert _base("1", role, date(2025, 4, 1)) == Decimal("1469.68")
    assert _base("1", role, date(2025, 3, 1)) == Decimal("1760.02")
    assert _base("1", frozenset(), date(2025, 3, 1)) == Decimal("1469.68")


def test_hunting_first_hire_level_two() -> None:
    """2022 p. 144: absent note, full level 2 ERN from first day."""
    assert _base("2", frozenset({"hunting_first_hire"}), date(2026, 3, 1)) == Decimal(
        "1760.02"
    )


def test_home_worker_union_leave_minimum() -> None:
    """2022 pp. 93, 201: designated leave, sixteen hours at minimum piece rate."""
    result = commercio_run(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        roles=frozenset({"lavorante_a_domicilio"}),
        facts=PeriodFacts(
            home_work=HomeWorkFacts(
                Decimal(0),
                tariff_minutes=Decimal(16 * 60),
                piecework_share=Decimal("0.0413"),
            )
        ),
    )
    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary")
    ] == [Decimal("178.47")]
    assert [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("allowance_home_work_indirect")
    ] == [Decimal("39.26")]
