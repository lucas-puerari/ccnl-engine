"""INPS circular 76/2022, section 3 p. 7 and section 11.2 p. 23.

'per gli apprendisti di qualsiasi tipologia ... artigianato lapidei, la
contribuzione CIGO e dovuta nella misura indicata ... lett. c) e d)'.
Art. 13(1)(d) is 3.30% for stone: not the 1.70% office tier (e).
The first semester stone level 5 at 70% of EUR 1,718.71 pays EUR 1,203.10;
3.30% is EUR 39.70, while 1.70% would be EUR 20.45.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.contribution.cigo.activity.rules import with_activity_cigo
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from italian_payroll_engine.regime.models import EmployerActivity
from italian_payroll_engine.sector.loaders import load_year_rules
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_first_semester_stone_apprentice_uses_operaio_cigo_even_if_clerical() -> None:
    """P. 23 cross-refers ALL stone apprentices to the 3.30% letter (d)."""
    run = march_run(
        "legno-lapidei-artigianato-confartigianato",
        "5",
        WorkerCategory.IMPIEGATO,
        contract=Apprentice(0, track="gruppo_2_lapidei_impiegati"),
    )
    salary = sum(
        (
            item.amount
            for item in run.pay_items
            if item.item_id.startswith("base_salary")
        ),
        Decimal(0),
    )
    assert salary == Decimal("1203.10")
    before = load_year_rules(2026, TaxSector.ARTIGIANATO, 10)
    after = with_activity_cigo(
        before, TaxSector.ARTIGIANATO, EmployerActivity.STONE_WORKING, 10
    )
    assert before.apprentice is not None
    assert after.apprentice is not None
    delta = (
        after.apprentice.employer_rate_months_0_11
        - before.apprentice.employer_rate_months_0_11
    )
    assert delta == Decimal("0.033")
    assert (salary * delta).quantize(Decimal("0.01")) == Decimal("39.70")
    assert (salary * Decimal("0.017")).quantize(Decimal("0.01")) == Decimal("20.45")
