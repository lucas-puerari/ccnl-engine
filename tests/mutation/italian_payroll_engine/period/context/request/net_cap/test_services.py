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
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.employment.metal_builders import crafts_run

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_HIRED = EmploymentPeriod(date(2025, 1, 1))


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


def _gross(
    end: date,
    *,
    ccnl: str = "pulizia-artigianato-confartigianato",
    track: str = "1-gruppo-4anni-L5",
    level: str = "5",
    elapsed: int = 48,
) -> Decimal:
    result = commercio_run(
        ccnl_id=ccnl,
        level_code=level,
        contract_type=Apprentice(
            months_elapsed=elapsed,
            track=track,
            training_ends_on=end,
            hired_on_unemployment_benefit=False,
        ),
        employment_period=_HIRED,
    )
    return result.period_gross


@pytest.mark.parametrize(
    ("end", "gross"),
    [
        pytest.param(date(2026, 3, 31), "1343.58", id="in-training"),
        pytest.param(date(2026, 3, 15), "1343.58", id="ends-inside"),
        pytest.param(date(2026, 2, 28), "1343.58", id="after"),
        pytest.param(date(2025, 3, 1), "1343.58", id="last-month-of-the-year"),
        pytest.param(date(2025, 2, 28), "1393.14", id="after-the-year"),
    ],
)
def test_the_cap_lasts_as_long_as_the_lower_contributions(
    end: date, gross: str
) -> None:
    """The whole pay is cut in training and for a year after it."""
    assert _gross(end) == Decimal(gross)


def test_a_clause_on_the_training_alone_ends_with_it() -> None:
    """Turismo art. 58 c. 3 says nothing of the worker kept on."""
    after, later = (
        _gross(end, ccnl="turismo-federalberghi", track="standard", level="4")
        for end in (date(2026, 2, 28), date(2024, 2, 28))
    )

    assert after == later


def test_only_the_converted_stretch_is_capped_for_lapidei() -> None:
    """2013 renewal p. 35: cap EUR 2,111.34 to EUR 2,035.98 after training.

    In a split March, 10/22 stays at level C; 12/22 is capped: EUR 2,070.23.
    """
    inside, after = (
        _gross(
            end,
            ccnl="lapidei-industria",
            track="professionalizzante_c_as",
            level="C",
            elapsed=32,
        )
        for end in (date(2026, 3, 15), date(2026, 2, 28))
    )

    assert (inside, after) == (Decimal("2070.23"), Decimal("2035.98"))


@pytest.mark.parametrize(
    ("end", "gross"),
    [
        pytest.param(date(2026, 3, 31), "1598.03", id="in-training"),
        pytest.param(date(2026, 3, 15), "1630.19", id="ends-inside"),
        pytest.param(date(2026, 2, 28), "1656.98", id="after"),
    ],
)
def test_the_days_after_the_training_are_paid_whole(end: date, gross: str) -> None:
    """Metal crafts art. 27 point 9 caps the apprentice, not the worker kept on.

    Level 4 at 100%: 1,656.98 x 0.9081 / 0.9416 is 1,598.03.  A training ended
    on the 15th has 10/22 of it, 726.38, and 12/22 of the whole, 903.81.
    """
    result = crafts_run(
        sector="metalmeccanica",
        level="4",
        category=WorkerCategory.OPERAIO,
        contract_type=Apprentice(
            months_elapsed=58,
            track="operai",
            training_ends_on=end,
            hired_on_unemployment_benefit=False,
        ),
        employment_period=EmploymentPeriod(date(2021, 5, 1)),
    )

    assert result.period_gross == Decimal(gross)
