"""Sanità role-restricted patient-care allowance through the public payroll API."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    NoPensionFund,
    PeriodState,
    Permanent,
    WorkerCategory,
)
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

_ENGINE = PayrollEngine.bundled()


def _items(
    year: int, level: str, role: str, *, thirteenth: bool = False
) -> dict[str, Decimal]:
    month = 12 if thirteenth else 1
    run = (
        PayrollRun.thirteenth(year, month)
        if thirteenth
        else PayrollRun.regular(year, month)
    )
    result = _ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="sanita-aran",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                seniority=new_hire(year),
                roles=frozenset({role}),
                tfr_fund=no_tfr_fund(year),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )
    return {item.item_id: item.amount for item in result.pay_items}


def _amount(items: dict[str, Decimal], code: str) -> Decimal:
    return sum((amount for key, amount in items.items() if code in key), Decimal(0))


@pytest.mark.parametrize(
    ("year", "level", "role", "tutela", "nursing"),
    [
        (2026, "PROFESSIONISTI", "ostetrica", "87.79", "0"),
        (2026, "PROFESSIONISTI", "fisioterapista", "51.97", "0"),
        (2026, "PROFESSIONISTI", "infermiere", "0", "87.79"),
        (2026, "ASSISTENTI", "oss_senior", "46.40", "0"),
        (2026, "OPERATORI", "oss", "43.51", "0"),
    ],
)
def test_sanita_tutela_regular(
    year: int, level: str, role: str, tutela: str, nursing: str
) -> None:
    """The eligible profile receives only its own allowance."""
    items = _items(year, level, role)
    assert _amount(items, "IND_TUTELA_MALATO") == Decimal(tutela)
    assert _amount(items, "IND_SPECIFICITA_INFERMIERISTICA") == Decimal(nursing)


@pytest.mark.parametrize(
    ("on", "expected"), [(date(2024, 1, 1), "80.73"), (date(2023, 1, 1), "41.10")]
)
def test_sanita_tutela_historical_rates(on: date, expected: str) -> None:
    """Historical rates are present even without bundled historical tax rules."""
    # The bundled public payroll API has no pre-2025 tax-year tables.
    allowances = (
        load_ccnl("sanita-aran").level_by_code("PROFESSIONISTI").fixed_allowances
    )
    ostetrica = next(a for a in allowances if a.role == "ostetrica")
    assert ostetrica.monthly.value_at(on) == Decimal(expected)


def test_sanita_tutela_excluded_from_thirteenth() -> None:
    """The December extra month omits all twelve-payment allowances."""
    items = _items(2026, "PROFESSIONISTI", "ostetrica", thirteenth=True)
    assert _amount(items, "IND_TUTELA_MALATO") == 0
    assert _amount(items, "IND_SPECIFICITA_INFERMIERISTICA") == 0
    assert sum(items.values()) > 0
