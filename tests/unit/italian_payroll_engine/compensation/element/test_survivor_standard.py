"""Standard apprentices receive their own dated, service-gated role supplements."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _contract_chain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice


@pytest.mark.parametrize(
    ("month", "perequativo", "cash", "cash_second"),
    [(6, "30.26", "87.90", "87.65"), (7, "30.51", "88.75", "88.50")],
)
def test_standard_apprentice_reprices_dated_hourly_component(
    month: int, perequativo: str, cash: str, cash_second: str
) -> None:
    """At 75%, base 1970.37 x .75 = 1477.78; EPA 30 whole.

    June EPA hourly .10 x 168 adds 16.80 to cashier's 5% base;
    July .20 x 168 adds 33.60. Gate EPA at four months of service.
    """
    ccnl = load_ccnl("logistica-trasporto-confetra")
    level = ccnl.level_by_code("3S")
    hourly = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2025, 1, 1),
                valid_until=date(2026, 7, 1),
                value=Decimal("0.10"),
            ),
            ValidityPeriod(
                valid_from=date(2026, 7, 1), valid_until=None, value=Decimal("0.20")
            ),
        )
    )
    allowances = tuple(
        a.model_copy(
            update={
                "service_months_threshold": 4,
                "tfr_excluded_categories": (WorkerCategory.OPERAIO,),
                "hourly": hourly,
            }
        )
        if a.code == "EPA"
        else a
        for a in level.fixed_allowances
    )
    level = level.model_copy(update={"fixed_allowances": allowances})
    ccnl = ccnl.model_copy(
        update={
            "levels": tuple(
                level if item.code == "3S" else item for item in ccnl.levels
            )
        }
    )
    chain, scaling = _contract_chain(
        ccnl,
        level,
        Apprentice(5, track="standard"),
        date(2026, month, 1),
        seniority_months=5,
        increment_months=0,
        roles=frozenset({"cassiere"}),
        worker_category=WorkerCategory.OPERAIO,
        hired_on=None,
    )
    assert (
        chain.base,
        chain.seniority,
        tuple((a.code, v, a.tfr_relevant) for a, v in chain.allowances),
        chain.limitations,
    ) == (
        Decimal("1477.78"),
        Decimal(0),
        (
            ("EPA", Decimal(30), False),
            ("EDR_2021", Decimal(10), True),
            ("EDR_2011", Decimal(10), True),
            ("EDR_2011_SEZIONE_SECONDA", Decimal(5), True),
            ("ELEMENTO_PEREQUATIVO", Decimal(perequativo), True),
            ("INDENNITA_TRASPORTI_SPECIALI", Decimal("193.10"), True),
            ("INDENNITA_CASSA", Decimal(cash), False),
            ("INDENNITA_CASSA_SEZIONE_SECONDA", Decimal(cash_second), False),
        ),
        (),
    )
    assert scaling is not None
    assert scaling.percentage == Decimal("0.75")
    assert scaling.scaled == (
        "base_salary",
        "INDENNITA_CASSA",
        "INDENNITA_CASSA_SEZIONE_SECONDA",
    )
