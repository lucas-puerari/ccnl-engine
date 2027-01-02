"""AIOP-ARIS Art. 62, pp. 92-93, and Art. 52, pp. 84-85."""

from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")
_CCNL = "sanita-privata-aiop-aris"


@pytest.mark.parametrize(
    ("grade", "salary"),
    [("DS", "2101.08"), ("DS1", "2180.26"), ("DS2", "2261.56"), ("DS3", "2345.38")],
)
@pytest.mark.parametrize(
    "role", ["healthcare_coordinator", "protected_healthcare_coordinator"]
)
def test_coordination_continues_while_the_ds_assignment_lasts(
    grade: str, salary: str, role: str
) -> None:
    """Fixed 129.11 in thirteen runs, plus an agreed 100 in ordinary months."""
    roles = frozenset({role})
    award = IndividualElement("coordination_variable", Decimal(100))
    plain = commercio_run(ccnl_id=_CCNL, level_code=grade)
    ordinary = commercio_run(
        ccnl_id=_CCNL, level_code=grade, roles=roles, individual_elements=(award,)
    )
    thirteenth = commercio_run(
        ccnl_id=_CCNL,
        level_code=grade,
        roles=roles,
        individual_elements=(award,),
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
    )
    assert plain.period_gross == Decimal(salary)
    assert ordinary.period_gross == Decimal(salary) + Decimal("229.11")
    assert thirteenth.period_gross == Decimal(salary) + Decimal("129.11")
