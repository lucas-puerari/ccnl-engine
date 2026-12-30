"""A run of a CCNL with provincial tables, through the public engine.

The bundle holds no table and no CCNL declares a family yet: the runs read
Edilizia ANCE with the family set and a table of Modena built here.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    PeriodState,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER
from tests.mutation.italian_payroll_engine.territorial.builders import (
    FAMILY,
    element,
    its,
    series,
    table,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.territorial.models import TerritorialTable

_TABLE = table(
    its(),
    element("mensa", "daily_allowance", value=series("5.00")),
    element(
        "cassa_contributi",
        "fund_rate",
        categories=["operaio"],
        employer_rate=series("0.02"),
        employee_rate=series("0.005"),
        rate_allowances=["its"],
    ),
    element("evr", "monthly_allowance", value=series("50.00", "2026-06-01")),
)


class _Repository(BundledKnowledgeRepository):
    """The bundle, with Edilizia ANCE in a family and a table of Modena."""

    def __init__(
        self, family: str | None = FAMILY, modena: TerritorialTable = _TABLE
    ) -> None:
        self._family = family
        self._modena = modena

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = super().load_ccnl(ccnl_id)
        meta = ccnl.meta.model_copy(update={"territorial_family": self._family})
        return ccnl.model_copy(update={"meta": meta})

    def load_territorial_tables(self, family: str) -> tuple[TerritorialTable, ...]:
        return (self._modena,) if family == FAMILY else ()


#: The non-blocking notices of the conditions and of the site meal days.
_NOTICES = frozenset({"territorial_condition_unstated", "site_meal_days_unknown"})


def _run(
    province: str | None = "IT-MO",
    family: str | None = FAMILY,
    modena: TerritorialTable = _TABLE,
) -> PeriodResult:
    return PayrollEngine(repository=_Repository(family, modena)).calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="1",
                category=WorkerCategory.OPERAIO,
                seniority=new_hire(2026),
                roles=frozenset(),
                tfr_fund=no_tfr_fund(2026),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(100)),
                presence_days=20,
                work_province=province,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )


def _amounts(result: PeriodResult) -> dict[str, Decimal]:
    return {item.item_id: item.amount for item in result.pay_items}


def _territorial(result: PeriodResult) -> list[CalculationIssue]:
    return [
        i
        for i in result.issues
        if i.capability == "territorial_supplement" and i.code not in _NOTICES
    ]


def _blockers(result: PeriodResult) -> set[tuple[str, str]]:
    """Return the blockers of the provincial issues, by code and detail.

    Returns:
        ``(code, detail)`` of each blocker the issues raise; the open
        limitation of the ITS of Edilizia ANCE is not one of them.
    """
    return {
        (b.code.value, b.detail)
        for b in result.blockers
        if b.feature == "territorial_supplement" and b.code.value != "open_limitation"
    }


def test_the_table_of_the_province_is_paid() -> None:
    """ITS 1.00 x 100 h, mensa 5.00 x 20 days, Cassa 2% and 0.5% of 646.00 + 100."""
    result = _run()
    amounts = _amounts(result)
    assert amounts["allowance_its_2026-03-regular"] == Decimal("100.00")
    assert amounts["allowance_mensa_2026-03-regular"] == Decimal("100.00")
    assert amounts["base_salary_2026-03-regular"] == Decimal("646.00")
    assert amounts["cassa_contributi_2026-03-regular_er"] == Decimal("14.92")
    assert amounts["cassa_contributi_2026-03-regular_emp"] == Decimal("3.73")
    assert "allowance_evr_2026-03-regular" not in amounts


def test_an_element_not_yet_in_force_is_named() -> None:
    """The EVR from June has no value in March: incomplete, never a zero."""
    result = _run()
    (issue,) = _territorial(result)
    assert issue.code == "territorial_value_missing"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.cause is IssueCause.RULE
    assert issue.fact is None
    assert _blockers(result) == {("missing_rule", "territorial_value_missing")}
    assert not result.is_payable
    assert issue.message == (
        "the edilizia-industria table of IT-MO has no value of evr for this "
        "worker on 2026-03-01 (no period in force, or the worker category is "
        "not known): the amounts shown leave them out"
    )


def test_an_unknown_province_is_a_missing_fact() -> None:
    """No province: no provincial element, a missing work_province."""
    result = _run(None)
    (issue,) = _territorial(result)
    assert issue.code == "work_province_unknown"
    assert issue.fact == "work_province"
    assert issue.cause is IssueCause.FACT
    assert issue.status is CalculationStatus.INCOMPLETE
    assert "edilizia-industria tables" in issue.message
    assert issue.message.endswith("state PeriodFacts.work_province")
    assert _blockers(result) == {("missing_fact", "work_province")}
    assert not result.is_payable
    amounts = _amounts(result)
    assert "allowance_its_2026-03-regular" not in amounts
    assert "cassa_contributi_2026-03-regular_er" not in amounts


def test_a_province_without_table_is_named() -> None:
    """Ragusa: no table of the family, an incomplete rule issue."""
    result = _run("IT-RG")
    (issue,) = _territorial(result)
    assert issue.code == "territorial_table_missing"
    assert issue.cause is IssueCause.RULE
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.message == (
        "the bundle holds no edilizia-industria table for IT-RG: the amounts "
        "shown leave out its provincial elements and funds"
    )
    assert "allowance_its_2026-03-regular" not in _amounts(result)
    assert _blockers(result) == {("missing_rule", "territorial_table_missing")}
    assert not result.is_payable


def test_a_ccnl_without_family_reads_no_province() -> None:
    """Without a family the province changes nothing and raises no issue."""
    without = _run(None, family=None)
    stated = _run("IT-MO", family=None)
    assert _territorial(without) == []
    assert _territorial(stated) == []
    assert _blockers(without) == _blockers(stated) == set()
    assert _amounts(without) == _amounts(stated)


def test_a_table_in_force_raises_no_provincial_blocker() -> None:
    """Every element of Modena in force: the ITS paid, no provincial issue."""
    result = _run(modena=table(its()))
    assert _territorial(result) == []
    assert _blockers(result) == set()
    assert _amounts(result)["allowance_its_2026-03-regular"] == Decimal("100.00")
