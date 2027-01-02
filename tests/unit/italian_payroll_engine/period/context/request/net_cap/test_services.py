"""The net cap after the training, and in the month the training ends inside.

Pulizia artigianato art. 58 point 7, level 5 in March 2026: the ceiling of
1,393.14 at 9.19% is 1,343.58 at the 5.84% of an apprentice, 49.56 less.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.element.types import (
    ApprenticeshipScaling,
    MonthlyPayChain,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.context.agreement.services import (
    RunContract,
    load_contract,
)
from italian_payroll_engine.period.context.request.net_cap.services import (
    _capped,
    _on_lower_contributions,
    net_capped,
    stretch_capped,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")


def _request() -> tuple[PeriodCalculationRequest, RunContract]:
    """Build the March contract for the cleaning agreement.

    Returns:
        The request and its resolved agreement.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="pulizia-artigianato-confartigianato",
        level_code="5",
        opening_state=PeriodState.zero(),
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(date(2022, 1, 1)),
    )
    return request, load_contract(request, bundled_repository())


def test_completed_training_uses_the_hire_date_to_date_its_end() -> None:
    """Four years from January 2022 ends in December 2025, within the benefit year."""
    request, contract = _request()
    apprentice = Apprentice(
        50, "1-gruppo-4anni-L5", hired_on_unemployment_benefit=False
    )
    expected = replace(apprentice, months_elapsed=47)
    assert _on_lower_contributions(request, contract, apprentice) == expected


def test_no_hire_date_and_declared_end() -> None:
    """A declared end needs no employment period to keep the benefit."""
    request, contract = _request()
    apprentice = Apprentice(
        50, training_ends_on=date(2025, 12, 31), hired_on_unemployment_benefit=False
    )
    expected = replace(apprentice, months_elapsed=47)
    assert (
        _on_lower_contributions(
            replace(request, employment_period=None), contract, apprentice
        )
        == expected
    )


def test_training_without_percentage_is_not_capped() -> None:
    """A lower-level apprentice has no percentage to reduce."""
    request, contract = _request()
    apprentice = Apprentice(10, "1-gruppo-4anni-L5")
    request = replace(request, contract_type=apprentice)
    pay = (MonthlyPayChain(Decimal(2000), Decimal(0), ()), None)
    assert net_capped(request, contract, None, None, pay) is pay


def test_cap_without_excess_preserves_pay_pair() -> None:
    """No reduction keeps the original pair and its absent scaling."""
    request, contract = _request()
    apprentice = Apprentice(10, "1-gruppo-4anni-L5")
    pay = (MonthlyPayChain(Decimal(10), Decimal(0), ()), None)
    assert _capped(request, contract, None, apprentice, pay) is pay


def test_stretches_without_a_cap_leave_apprentice_pay_unchanged() -> None:
    """Without a cap clause even large apprentice pay is unchanged."""
    request, contract = _request()
    parameters = contract.ccnl.parameters.model_copy(
        update={"apprentice_net_cap": None}
    )
    contract = replace(
        contract, ccnl=contract.ccnl.model_copy(update={"parameters": parameters})
    )
    request = replace(request, contract_type=Apprentice(10, "1-gruppo-4anni-L5"))
    chain = MonthlyPayChain(Decimal(2000), Decimal(0), ())
    chains = (chain, chain)
    scaling = ApprenticeshipScaling(Decimal(1), (), ())
    assert stretch_capped(request, contract, None, chains, scaling) is chains


def _category_case() -> tuple[
    PeriodCalculationRequest,
    RunContract,
    Apprentice,
    MonthlyPayChain,
    ApprenticeshipScaling,
]:
    """Use the postal category increments with a contractual net cap.

    Returns:
        The request, agreement, apprentice, pay and percentage.
    """
    request, cap_contract = _request()
    request = replace(
        request,
        ccnl_id="servizi-postali-appalto-fise",
        level_code="4",
        seniority=SeniorityFact(72, date(2026, 3, 1), SenioritySource.PAYSLIP),
    )
    contract = load_contract(request, bundled_repository())
    parameters = contract.ccnl.parameters.model_copy(
        update={
            "apprentice_net_cap": cap_contract.ccnl.parameters.apprentice_net_cap,
            "net_cap_after_training": True,
        }
    )
    contract = replace(
        contract, ccnl=contract.ccnl.model_copy(update={"parameters": parameters})
    )
    apprentice = Apprentice(
        40, training_ends_on=date(2026, 2, 28), hired_on_unemployment_benefit=False
    )
    chain = MonthlyPayChain(Decimal(2000), Decimal(0), ())
    return (
        request,
        contract,
        apprentice,
        chain,
        ApprenticeshipScaling(Decimal(1), (), ()),
    )


def test_qualified_ceiling_includes_the_workers_category_increment() -> None:
    """Postal level 4: 1,409.19 plus 10.33 EDR and 44.94 increment."""
    request, contract, apprentice, chain, scaling = _category_case()
    expected = (
        (Decimal("1409.19") + Decimal("10.33") + Decimal("44.94"))
        * Decimal("0.9024333")
        / Decimal("0.9359333")
    )
    expected = Decimal(2000) - (Decimal(2000) - expected).quantize(Decimal("0.01"))
    capped, _ = _capped(
        request, contract, WorkerCategory.OPERAIO, apprentice, (chain, scaling)
    )
    assert capped.base == expected


def test_net_cap_uses_the_workers_category_after_training() -> None:
    """The qualified ceiling includes the postal operaio increment after training."""
    request, contract, apprentice, chain, scaling = _category_case()
    expected = (
        (Decimal("1409.19") + Decimal("10.33") + Decimal("44.94"))
        * Decimal("0.9024333")
        / Decimal("0.9359333")
    )
    expected = Decimal(2000) - (Decimal(2000) - expected).quantize(Decimal("0.01"))
    capped, _ = net_capped(
        request, contract, WorkerCategory.OPERAIO, apprentice, (chain, scaling)
    )
    assert capped.base == expected


def test_stretch_caps_use_the_workers_category() -> None:
    """Both stretches use the qualified postal operaio's increment."""
    request, contract, apprentice, chain, scaling = _category_case()
    request = replace(request, contract_type=apprentice)
    expected = (
        (Decimal("1409.19") + Decimal("10.33") + Decimal("44.94"))
        * Decimal("0.9024333")
        / Decimal("0.9359333")
    )
    expected = Decimal(2000) - (Decimal(2000) - expected).quantize(Decimal("0.01"))
    before, after = stretch_capped(
        request, contract, WorkerCategory.OPERAIO, (chain, chain), scaling
    )
    assert (before.base, after.base) == (expected, expected)


@pytest.mark.parametrize(
    ("after_training", "scaled", "lowered"),
    [(True, False, (False, True)), (False, True, (True, False))],
    ids=["lower_level_training", "clause_ends_with_training"],
)
def test_each_stretch_is_capped_only_where_the_clause_reaches_it(
    *, after_training: bool, scaled: bool, lowered: tuple[bool, bool]
) -> None:
    """The other stretch keeps 2,000 although it is above the ceiling too."""
    request, contract, apprentice, chain, scaling = _category_case()
    request = replace(request, contract_type=apprentice)
    parameters = contract.ccnl.parameters.model_copy(
        update={"net_cap_after_training": after_training}
    )
    contract = replace(
        contract, ccnl=contract.ccnl.model_copy(update={"parameters": parameters})
    )
    ceiling = (
        (Decimal("1409.19") + Decimal("10.33") + Decimal("44.94"))
        * Decimal("0.9024333")
        / Decimal("0.9359333")
    )
    capped = Decimal(2000) - (Decimal(2000) - ceiling).quantize(Decimal("0.01"))

    stretches = stretch_capped(
        request,
        contract,
        WorkerCategory.OPERAIO,
        (chain, chain),
        scaling if scaled else None,
    )

    assert [stretch.base for stretch in stretches] == [
        capped if cut else Decimal(2000) for cut in lowered
    ]
