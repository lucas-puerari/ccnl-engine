"""The notice of the provincial elements the employer states.

Roma: no signed document read gives the ITS of the operai or the premio di
produzione of the impiegati.  A run in Roma that does not state them is
noticed, without blocking; one that states them, or a run elsewhere or
without a province, is not.  Catania leaves the mensa to the employer too,
which the employer states with the code 'mensa'.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.employment.fact.province.validators import (
    CALLER_STATED,
    caller_stated_issue,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_repository
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.period.context.services import RunContext

_DAY = date(2026, 1, 1)
_ITS = SecondLevelElement("its", Decimal(200), SecondLevelAgreement.TERRITORIAL, _DAY)


def _run(
    province: str | None,
    category: WorkerCategory | None = WorkerCategory.OPERAIO,
    elements: tuple[SecondLevelElement, ...] = (),
) -> PeriodResult:
    impiegato = category is WorkerCategory.IMPIEGATO
    ccnl = "edilizia-ance-impiegati" if impiegato else "edilizia-ance"
    hours = None if impiegato else ContributableHours(Decimal(160))
    hired = SeniorityFact.since(date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code="2",
                category=category,
                seniority=hired,
                roles=frozenset(),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                provincial_pay_element=False,
                headcount=Headcount(10),
                second_level_elements=elements,
            ),
            facts=PeriodFacts(ordinary_hours_worked=hours, work_province=province),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )


def _notice(result: PeriodResult) -> str | None:
    found = [i for i in result.issues if i.code == CALLER_STATED]
    assert all(not i.blocks for i in found)
    return found[0].message if found else None


@pytest.mark.parametrize(
    ("category", "named"),
    [
        (WorkerCategory.OPERAIO, "of its:"),
        (WorkerCategory.IMPIEGATO, "of premio_produzione:"),
    ],
    ids=["operaio", "impiegato"],
)
def test_a_run_in_roma_is_noticed_of_its_category(
    category: WorkerCategory, named: str
) -> None:
    """Each category is told of its own element only."""
    message = _notice(_run("IT-RM", category))

    assert message is not None
    assert named in message
    assert "IT-RM" in message


def test_a_stated_element_is_not_noticed() -> None:
    """The ITS stated as a territorial element: no notice."""
    assert _notice(_run("IT-RM", elements=(_ITS,))) is None


def test_the_stated_codes_leave_the_others() -> None:
    """Catania: the mensa stated as an element leaves EVR and trasporto."""
    mensa = SecondLevelElement(
        "mensa", Decimal(100), SecondLevelAgreement.TERRITORIAL, _DAY
    )
    message = _notice(_run("IT-CT", elements=(mensa,)))
    plain = _notice(_run("IT-CT"))

    assert message is not None
    assert plain is not None
    assert "of evr, trasporto:" in message
    assert "of evr, mensa, trasporto:" in plain


def test_no_province_or_a_complete_table_is_not_noticed() -> None:
    """Milano states every element; a run without province is not noticed."""
    assert _notice(_run("IT-MI")) is None
    assert _notice(_run(None)) is None


def test_a_worker_of_no_known_category_is_told_of_every_element() -> None:
    """Without the category both the ITS and the premio are named."""
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=SimpleNamespace(
                meta=SimpleNamespace(territorial_family="edilizia-industria")
            )
        ),
        request=SimpleNamespace(
            work_province="IT-RM",
            employer=SimpleNamespace(second_level_elements=()),
        ),
        worker_category=None,
        repo=bundled_repository(),
    )
    issue = caller_stated_issue(cast("RunContext", ctx))

    assert issue is not None
    assert "of its, premio_produzione:" in issue.message


def test_a_ccnl_without_provincial_tables_is_not_noticed() -> None:
    """Commercio reads no provincial family, whatever the province of work."""
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                seniority=SeniorityFact.since(
                    date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                roles=frozenset(),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                provincial_pay_element=False, headcount=Headcount(10)
            ),
            facts=PeriodFacts(work_province="IT-RM"),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )

    assert _notice(result) is None
