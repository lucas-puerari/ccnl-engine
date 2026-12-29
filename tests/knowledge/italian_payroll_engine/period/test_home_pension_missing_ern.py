"""An enrolled pre-1993 home worker must declare the ERN tariff separately."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    PensionFundEnrolment,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def test_home_pension_cohort_requires_ern_tariff() -> None:
    """A whole home tariff cannot stand in for the ERN-only tariff."""
    with pytest.raises(
        InvalidInputError,
        match="ERN-only tariff must be stated for this pension cohort",
    ) as error:
        commercio_run(
            ccnl_id="tessile-smi",
            level_code="3",
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2020, 1, 1)),
            roles=frozenset({
                "lavorante_a_domicilio",
                "home_worker_pre_1993_public_insurance",
            }),
            pension_fund=PensionFundEnrolment(
                "PREVIMODA",
                Decimal("0.015"),
                tfr_to_fund=True,
                enrolled_on=date(2020, 1, 1),
            ),
            facts=PeriodFacts(home_work=HomeWorkFacts(Decimal(1000))),
        )
    assert error.value.field == "PeriodFacts.home_work.ern_tariff_pay"
