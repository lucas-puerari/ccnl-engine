"""Area Meccanica artigianato: EBNA, SAN.ARTI., FSBA, Fon.Te. and the pay outside.

EBNA print of 2026, PDF pages.

- Art. 11: 11.65 a month for twelve months, whole for a part time; 30.00 a month for
  thirteen months to the worker of a firm outside, by the hours and by the share of an
  apprentice, out of the TFR.
- Art. 12: 10.42 a month to SAN.ARTI., the fixed terms of twelve months included; or
  25.00 to the worker.
- Art. 42: Fon.Te., 1% of each side on the minimum.
- INPS takes 10% of the assistance share of EBNA, 3.1359% of it, and of SAN.ARTI.

Level 4 in March 2026, hired in January 2020: 1,656.98 + 65.16 = 1,722.14.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    TaxSector,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    HALF_TIME,
    crafts_run,
    posted,
)
from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    shares,
)
from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    posted as fund_items,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("metalmeccanico-artigianato")


def _run(funds: tuple[str, ...], *events: WorkEvent, **worker: Any) -> PeriodResult:  # noqa: ANN401
    return crafts_run(*events, firm={"contractual_funds": frozenset(funds)}, **worker)


def _paid(result: PeriodResult) -> Decimal:
    account = AccountKind.BILATERAL_FUND_EMPLOYER
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account), Decimal(0)
    )


@pytest.mark.parametrize(
    ("funds", "paid", "gross"),
    [
        (("ebna", "sanarti"), "22.07", "1722.14"),
        (("ebna",), "11.65", "1747.14"),
        (("sanarti",), "10.42", "1752.14"),
        ((), "0", "1777.14"),
    ],
    ids=["both", "no-sanarti", "no-ebna", "neither"],
)
def test_the_funds_or_the_pay_in_their_place(
    funds: tuple[str, ...], paid: str, gross: str
) -> None:
    """11.65 and 10.42 to the funds, or 30.00 and 25.00 to the worker."""
    result = _run(funds)

    assert abs(_paid(result)) == Decimal(paid)
    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("sector", "worker", "firm", "fsba"),
    [
        (None, "160.83", "471.49", ["2.58", "7.75"]),
        (TaxSector.ARTIGIANATO, "160.83", "471.49", ["2.58", "7.75"]),
        (TaxSector.INDUSTRIA, "158.25", "528.31", []),
        (TaxSector.TERZIARIO, "162.84", "508.22", []),
    ],
)
def test_the_firms_outside_the_fsba(
    sector: TaxSector | None, worker: str, firm: str, fsba: list[str]
) -> None:
    """Pp. 41 and 360: a firm of Title I or of the FIS pays EBNA and no FSBA.

    On 1,722: artigianato 9.34% and 27.38%; industria 9.19% and 30.68%; terziario
    of ten workers 9.45667% and 29.51333%.
    """
    result = crafts_run(
        firm={
            "inps_sector": sector,
            "contractual_funds": frozenset({"ebna", "sanarti"}),
        }
    )
    components = result.contribution_breakdown.components
    fund = [c.amount for c in components if c.name.startswith("solidarity_fund")]
    notices = [i.blocks for i in result.issues if i.code == "inps_sector_unknown"]

    assert posted(result)["inps_employee"] == Decimal(worker)
    assert posted(result)["inps_employer"] == Decimal(firm)
    assert fund == [Decimal(a) for a in fsba]
    assert abs(_paid(result)) == Decimal("22.07")
    assert notices == ([False] if sector is None else [])


def test_the_solidarity_of_the_two_funds() -> None:
    """11.65 x 3.1359% = 0.37 and 10.42 x 10% = 1.04, the employer's."""
    found = [
        i for i in _run(("ebna", "sanarti")).pay_items if "solidarity" in i.item_id
    ]

    assert [i.amount for i in found] == [Decimal("0.37"), Decimal("1.04")]


def test_the_thirteenth_of_a_firm_outside() -> None:
    """1,742.14 and both elements."""
    result = _run((), run=PayrollRun.thirteenth(2026, 12), month=12)

    assert result.period_gross == Decimal("1797.14")


def test_the_elements_are_not_in_the_tfr() -> None:
    """1,722.14 / 13.5 = 127.57, less 0.50% of 1,777.14, 8.89."""
    assert posted(_run(()))["tfr"] == Decimal("118.68")


@pytest.mark.parametrize(
    ("funds", "paid"), [((), "51.36"), (("ebna", "sanarti"), "49.77")]
)
def test_the_elements_are_in_the_overtime_hour(
    funds: tuple[str, ...], paid: str
) -> None:
    """1,777.14 / 173 x 1.25 x 4; without them 1,722.14."""
    hours = OvertimeEvent(date(2026, 3, 12), Decimal(4))

    assert posted(_run(funds, hours))["evt0"] == Decimal(paid)


@pytest.mark.parametrize(
    ("worker", "elements"),
    [
        (HALF_TIME, ("15.00", "12.50")),
        (
            {
                "contract_type": Apprentice(months_elapsed=2, track="operai"),
                "employment_period": EmploymentPeriod(date(2026, 1, 1)),
            },
            ("21.00", "17.50"),
        ),
    ],
    ids=["half-time", "apprentice-at-70"],
)
def test_the_elements_of_a_part_time_and_of_an_apprentice(
    worker: dict[str, Any], elements: tuple[str, str]
) -> None:
    """Half of 30.00 and 25.00, and 70% of them."""
    found = posted(_run((), **worker))

    assert (
        found["allowance_ebna_element"],
        found["allowance_sanarti_element"],
    ) == tuple(Decimal(e) for e in elements)


def test_the_quotas_of_a_part_time_are_whole() -> None:
    """11.65 "dovuta per intero", and the 10.42 no clause reduces."""
    assert abs(_paid(_run(("ebna", "sanarti"), **HALF_TIME))) == Decimal("22.07")


@pytest.mark.parametrize(
    ("ends", "paid"), [(date(2026, 12, 31), "22.07"), (date(2026, 12, 30), "11.65")]
)
def test_the_fixed_terms_of_twelve_months(ends: date, paid: str) -> None:
    """SAN.ARTI. enrols a fixed term of twelve months, not of less."""
    result = _run(
        ("ebna", "sanarti"),
        contract_type=FixedTerm(),
        employment_period=EmploymentPeriod(date(2026, 1, 1), ends),
    )

    assert abs(_paid(result)) == Decimal(paid)


def test_one_per_cent_of_each_side_to_fonte() -> None:
    """1% x 1,656.98 = 16.57 from the worker and from the firm, 1.66 to INPS."""
    result = member_run(
        "metalmeccanico-artigianato",
        "4",
        ("FONTE", "0.01"),
        3,
        None,
        category=WorkerCategory.OPERAIO,
    )

    assert fund_items(result) == shares("16.57", "16.57", "1.66")
