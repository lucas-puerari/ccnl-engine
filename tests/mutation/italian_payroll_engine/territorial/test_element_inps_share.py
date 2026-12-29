"""A fund rate whose Cassa states its own INPS treatment (Como).

The Cassa Edile delle Province di Como e Lecco leaves the 'Contributo
Indumenti da Lavoro' 0.55% and the 'Contribuzione Fondo Prevedi' 0.12% out
of its 15% formula: both take no share of the INPS base, and the Fondo
Prevedi, a mutualisation fund, owes no 10% solidarity (L. 166/1991 art. 9-bis
c. 4).

Level 2 operaio, Como, March 2026, 160 hours.  The Cassa sums that take the
15% (Cassa Edile 35.91 + 7.18, APE 54.20, addestramento 14.94, CPT 4.21,
RLST 4.67, prepensionamento 3.83, qualificazione 3.83) are 128.77; 15% is
19.3155, and the worker's 7.18 leaves the base: 12.1355, 12.14; the
vestiario 10.53 and the Fondo Prevedi 2.30 add nothing.  The INPS base
without any share is 2,363.84, 2,364 to the euro; with it 2,375.98, 2,376,
and the worker IVS 9.19% of it 218.35.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.territorial.loaders import load_territorial_tables
from italian_payroll_engine.territorial.models import TerritorialElement
from italian_payroll_engine.territorial.rules import with_territorial_elements
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE
from tests.mutation.italian_payroll_engine.territorial.builders import (
    FAMILY,
    element,
    series,
    table,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.agreement.models import CCNL
    from italian_payroll_engine.fund.health.models import ContractualFund

_DAY = date(2026, 3, 1)


def _fund(**fields: object) -> ContractualFund:
    ccnl = load_ccnl("edilizia-ance")
    ccnl = ccnl.model_copy(
        update={"meta": ccnl.meta.model_copy(update={"territorial_family": FAMILY})}
    )
    rate = element("fondo_prevedi", "fund_rate", employer_rate=series("0.0012"))
    outcome = with_territorial_elements(
        ccnl,
        (table(rate | fields),),
        "IT-MO",
        WorkerCategory.OPERAIO,
        "1",
        _DAY,
    )
    *_, fund = outcome.ccnl.parameters.health_funds
    return fund


def test_an_element_share_overrides_the_ccnl() -> None:
    """A share of 0 is kept, not read as unstated: no 15% of the CCNL."""
    fund = _fund(inps_base_share="0", solidarity_rate="0.10")

    assert fund.inps_base_share == 0
    assert fund.solidarity_rate == Decimal("0.10")


def test_an_element_without_a_share_takes_the_ccnl() -> None:
    """No share of its own: the CCNL 15%, and no solidarity."""
    fund = _fund()

    assert fund.inps_base_share == Decimal("0.15")
    assert fund.solidarity_rate == 0


def test_an_element_share_of_one_is_kept() -> None:
    """Any stated share replaces the CCNL's."""
    assert _fund(inps_base_share="1").inps_base_share == 1


@pytest.mark.parametrize(
    "fields",
    [{"inps_base_share": "0"}, {"solidarity_rate": "0.10"}],
    ids=["share", "solidarity"],
)
def test_an_allowance_states_no_fund_treatment(fields: dict[str, str]) -> None:
    """Only a fund rate carries an INPS share or a solidarity."""
    data = element("its", "monthly_allowance", value=series("10.00")) | fields
    with pytest.raises(ValidationError, match="an allowance states no fund rate"):
        TerritorialElement.model_validate(data)


@pytest.mark.parametrize(
    "fields",
    [
        {"inps_base_share": "-0.01"},
        {"inps_base_share": "1.01"},
        {"solidarity_rate": "-0.01"},
        {"solidarity_rate": "1"},
    ],
)
def test_the_fund_treatment_bounds(fields: dict[str, str]) -> None:
    """A share from 0 to 1, a solidarity from 0 below 1."""
    data = element("fondo", "fund_rate", employer_rate=series("0.01")) | fields
    with pytest.raises(ValidationError):
        TerritorialElement.model_validate(data)


class _WithoutShare(BundledKnowledgeRepository):
    """The bundle, with Edilizia ANCE stating no Cassa Edile share."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = super().load_ccnl(ccnl_id)
        parameters = ccnl.parameters.model_copy(
            update={"cassa_edile_inps_base_share": None}
        )
        return ccnl.model_copy(update={"parameters": parameters})


def _run(engine: PayrollEngine = ENGINE) -> PeriodResult:
    return engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="2",
                category=WorkerCategory.OPERAIO,
                seniority=SeniorityFact.since(
                    date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                roles=frozenset(),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
                employment_period=EmploymentPeriod(date(2020, 1, 1), None),
            ),
            employer=EmployerProfile(
                provincial_pay_element=False, headcount=Headcount(10)
            ),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(160)),
                work_province="IT-CO",
                presence_days=20,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )


def _ivs_employee(result: PeriodResult) -> tuple[Decimal, Decimal]:
    (component,) = [
        c for c in result.contribution_breakdown.components if c.name == "ivs_employee"
    ]
    return component.base, component.amount


def _amount(result: PeriodResult, item_id: str) -> Decimal:
    (amount,) = [i.amount for i in result.pay_items if i.item_id == item_id]
    return amount


def test_como_vestiario_and_fondo_prevedi_take_no_share() -> None:
    """12.14 more in the base; no solidarity on the Fondo Prevedi.

    The 18.5% of Como is on the EDR too.
    """
    with_share = _run()
    without = _run(PayrollEngine(repository=_WithoutShare()))
    items = {i.item_id for i in with_share.pay_items}

    assert _amount(with_share, "fondo_prevedi_2026-03-regular_er") == Decimal("2.30")
    assert _amount(with_share, "vestiario_2026-03-regular_er") == Decimal("10.53")
    assert "fondo_prevedi_2026-03-regular_solidarity" not in items
    assert _ivs_employee(without) == (Decimal("2364.00"), Decimal("217.25"))
    assert _ivs_employee(with_share) == (Decimal("2376.00"), Decimal("218.35"))


def test_the_bundled_como_element() -> None:
    """The Como table states no share for vestiario and Fondo Prevedi."""
    (como,) = [
        t
        for t in load_territorial_tables("edilizia-industria")
        if "IT-CO" in t.provinces
    ]
    elements = {e.code: e for e in como.elements}

    assert elements["fondo_prevedi"].inps_base_share == 0
    assert elements["fondo_prevedi"].solidarity_rate == 0
    assert elements["vestiario"].inps_base_share == 0
    assert elements["ape"].inps_base_share is None
    assert elements["fondo_prepensionamenti"].solidarity_rate == 0
