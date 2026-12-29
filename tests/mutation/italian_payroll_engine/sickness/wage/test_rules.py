"""Cooperative agricole art. 63: the OTI wage of 1 February, derived.

Level 5 earns 1635.38 a month from 1 May 2025 and 1660.38 from 1 May 2026;
a run of July 2026 takes the wage of 1 February: (1635.38 + 169.00 of
salario integrativo) / 26 = 69.399... -> 69.40 a day.  Five sick days from
Monday 6 July: three waiting days 3 x 0.80 x 69.40 = 166.56, then 0.80 x
69.40 x 2 = 111.04 less the INPS share.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SecondLevelAgreement,
    SecondLevelElement,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.wage.rules import derived_wages

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_CCNL = "cooperative-consorzi-agricoli"
_MONDAY = date(2026, 7, 6)


def _element(
    valid_from: date = date(2025, 1, 1), levels: tuple[str, ...] = ()
) -> SecondLevelElement:
    return SecondLevelElement(
        code="salario_integrativo",
        monthly=Decimal("169.00"),
        agreement=SecondLevelAgreement.TERRITORIAL,
        valid_from=valid_from,
        levels=levels,
    )


def _operai() -> SicknessRules:
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    return work.sickness_rules_by_category[WorkerCategory.OPERAIO]


def _ctx(
    elements: tuple[SecondLevelElement, ...] = (_element(),),
    *,
    part: Decimal = Decimal(1000),
    full: Decimal = Decimal(1000),
    level: object | None = None,
) -> RunContext:
    ccnl = load_ccnl(_CCNL)
    found = level or next(lv for lv in ccnl.levels if lv.code == "5")
    return cast(
        "RunContext",
        SimpleNamespace(
            cp=SimpleNamespace(year=2026),
            contract=SimpleNamespace(level=found),
            request=SimpleNamespace(
                level_code="5",
                employer=SimpleNamespace(second_level_elements=elements),
            ),
            regular_chain=SimpleNamespace(base=part),
            full_time_chain=SimpleNamespace(base=full),
        ),
    )


def test_the_wage_of_1_february_with_the_salario_integrativo() -> None:
    """(1635.38 + 169.00) / 26 = 69.40, not the 1660.38 of May."""
    assert derived_wages(_ctx(), _operai(), fixed_term=False) == {
        2026: Decimal("69.40")
    }


def test_the_national_wage_alone_without_an_element() -> None:
    """1635.38 / 26 = 62.899... -> 62.90."""
    assert derived_wages(_ctx(()), _operai(), fixed_term=False) == {
        2026: Decimal("62.90")
    }


@pytest.mark.parametrize(
    "element",
    [_element(valid_from=date(2026, 2, 2)), _element(levels=("4",))],
    ids=["after-1-february", "other-level"],
)
def test_an_element_not_paid_on_1_february_is_left_out(
    element: SecondLevelElement,
) -> None:
    """An element from 2 February, or of another level: 62.90."""
    assert derived_wages(_ctx((element,)), _operai(), fixed_term=False) == {
        2026: Decimal("62.90")
    }


def test_a_part_time_worker_takes_the_proportion() -> None:
    """Half the full-time pay: 1804.38 / 2 / 26 = 34.699... -> 34.70."""
    ctx = _ctx(part=Decimal(500), full=Decimal(1000))
    assert derived_wages(ctx, _operai(), fixed_term=False) == {2026: Decimal("34.70")}


def test_a_zero_full_time_pay_keeps_the_whole_wage() -> None:
    """No full-time pay to divide by: the ratio is 1."""
    ctx = _ctx(part=Decimal(0), full=Decimal(0))
    assert derived_wages(ctx, _operai(), fixed_term=False) == {2026: Decimal("69.40")}


def test_no_wage_is_derived_where_none_is_owed() -> None:
    """OTD, a rule on the pay quota, no rule, or no minimum on 1 February."""
    plain = _operai().model_copy(update={"reference_wage_base": False})
    assert derived_wages(_ctx(), _operai(), fixed_term=True) == {}
    assert derived_wages(_ctx(), plain, fixed_term=False) == {}
    assert derived_wages(_ctx(), None, fixed_term=False) == {}
    level = next(lv for lv in load_ccnl(_CCNL).levels if lv.code == "5")
    later = level.model_copy(
        update={
            "base_salary": TimeSeries(
                periods=(
                    ValidityPeriod(
                        valid_from=date(2026, 5, 1),
                        valid_until=None,
                        value=Decimal(1660),
                    ),
                )
            )
        }
    )
    assert derived_wages(_ctx(level=later), _operai(), fixed_term=False) == {}


def _run(wage: dict[int, Decimal] | None) -> dict[str, object]:
    episode = SicknessEpisode(
        "five",
        _MONDAY,
        _MONDAY + timedelta(days=4),
        inps_recognized=True,
        contractual_daily_wage_by_year=wage,
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="5",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1), None),
                seniority=SeniorityFact.since(
                    date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                extra_legem_fund_member=False,
                second_level_elements=(_element(),),
            ),
            facts=PeriodFacts(events=(episode,)),
        )
    )
    decision = next(d for d in result.decisions if d.capability == "sickness")
    codes = {i.code for i in result.issues}
    return {**decision.inputs, "codes": codes}


def test_a_period_derives_the_oti_wage() -> None:
    """July 2026, no wage stated: 166.56 waiting days, 111.04 less INPS."""
    paid = _run(None)
    assert paid["carenza_pay"] == Decimal("166.56")
    inps = cast("Decimal", paid["inps_indemnity"])
    assert inps > 0
    assert paid["employer_integration"] == Decimal("111.04") - inps
    assert "sickness_reference_wage_unknown" not in cast("set[str]", paid["codes"])


def test_a_stated_wage_replaces_the_derived_one() -> None:
    """A stated 80.00: the waiting days 3 x 64.00 = 192.00."""
    assert _run({2026: Decimal(80)})["carenza_pay"] == Decimal("192.00")
