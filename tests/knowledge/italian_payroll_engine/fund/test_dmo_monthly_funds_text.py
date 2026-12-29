"""DMO arts. 18, 19, 20, 49 and 114: the funds of a month.

Testo Unico of 29 September 2025, PDF pages.

- Art. 19 (p. 16): Fondo EST, 13.00 of the employer from 1 April 2025 and 2.00 of
  the worker.  An apprentice is enrolled (art. 49, p. 24).
- Art. 20 (p. 16): the quadri, 390 a year of the employer in 2026, a twelfth 32.50,
  and 56 / 12 = 4.67 of the worker.
- Art. 114 c. 6 (p. 39): QUADRIFOR, "euro 75,00 (settantacinque/00), di cui euro
  50,00 (cinquanta/00) a carico azienda e euro 25,00 (venticinque/00) a carico del
  lavoratore" a year: 4.17 and 2.08 a month.  C. 1 rests it on "adesione
  volontaria": nothing when the employer does not name it.
- Art. 18 (p. 15): E.Bi.Di.M., 0.10% of the employer and 0.05% of the worker on paga
  base and contingenza: 1,781.68 gives 1.78 and 0.89.
- Declaration under art. 20 (p. 17): Sanimpresa, "costituita per Roma e Provincia";
  the firm that omits it pays "un dodicesimo della quota annua dovuta dall'azienda
  per la copertura di cui sopra, incrementato di euro 5,00, da corrispondere per
  quattordici mensilità".  The circular 1/25 of Fondo Est raises the quota for the
  Terziario alone and leaves 11 euro a month to the others: 11.00, and 16.00.
- Art. 239 (p. 66): the contributi di assistenza contrattuale, at the rate the
  employer states.
- First enrolment: "euro 30,00 per ciascun lavoratore" at the Fondo EST when the
  firm joins (art. 19 cc. 8-9, p. 16); 340.00 for a quadro at QuAS, by the
  resolutions of the Cassa (art. 20 c. 3, p. 16).

The solidarity contribution is 10% of the employer's share of a health fund: 1.30,
3.25, 1.10; 43.00 and 4.30 with the fee of the Fondo EST.

In an unpaid leave of a whole month the Fondo EST suspends the contributions.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PeriodFacts
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.fund.health.suspension.rules import SUSPENDED
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FundRate,
    FundRateBase,
    Permanent,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_ASSISTANCE = "assistenza_contrattuale"


@pytest.mark.parametrize(
    ("level", "contract", "fund", "posted"),
    [
        ("IV", Permanent(), "fondo_est", ["13.00", "1.30", "2.00"]),
        (
            "IV",
            Apprentice(months_elapsed=14, track="standard_II_V"),
            "fondo_est",
            ["13.00", "1.30", "2.00"],
        ),
        ("Q", Permanent(), "quas", ["32.50", "3.25", "4.67"]),
        ("Q", Permanent(), "quadrifor", ["4.17", "2.08"]),
        ("Q", Permanent(), "fondo_est", []),
        ("IV", Permanent(), "ebidim", ["1.78", "0.89"]),
    ],
    ids=[
        "fondo_est",
        "fondo-est-apprentice",
        "quadri",
        "quadrifor",
        "no-fondo-est-for-quadri",
        "ebidim",
    ],
)
def test_the_month_of_each_fund(
    level: str, contract: Permanent | Apprentice, fund: str, posted: list[str]
) -> None:
    """The employer's share, its solidarity contribution, the worker's share."""
    result = commercio_run(
        ccnl_id="dmo-federdistribuzione",
        level_code=level,
        contract_type=contract,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        employer=EmployerProfile(
            headcount=Headcount(20),
            contractual_funds=frozenset({"ebidim", "fondo_est", "quas", "quadrifor"}),
        ),
    )

    assert amounts(result, fund) == [Decimal(a) for a in posted]


def test_an_unpaid_leave_suspends_the_fondo_est() -> None:
    """The whole of March in an unpaid leave: no share, no solidarity."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(176),
            end_date=date(2026, 3, 31),
            working_days=26,
            suspends_accrual=True,
            no_pay_due=True,
        ),
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        employer=EmployerProfile(
            headcount=Headcount(20),
            contractual_funds=frozenset({"ebidim", "fondo_est"}),
        ),
    )

    assert amounts(result, "fondo_est") == []
    assert SUSPENDED in {i.code for i in result.issues}


def test_quadrifor_is_not_posted_unless_the_employer_names_it() -> None:
    """No share and no element: the fund is voluntary."""
    result = commercio_run(
        ccnl_id="dmo-federdistribuzione",
        level_code="Q",
        employer=EmployerProfile(
            headcount=Headcount(20), contractual_funds=frozenset({"ebidim", "quas"})
        ),
    )

    assert amounts(result, "quadrifor") == []
    assert amounts(result, "allowance_quadrifor") == []


def test_the_contractual_assistance_takes_the_rate_the_employer_states() -> None:
    """Art. 239 prints none: 1.00% and 0.10% of 1,823.00 are an example."""
    result = commercio_run(
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        employer=EmployerProfile(
            headcount=Headcount(20),
            contractual_funds=frozenset({"ebidim", "fondo_est", _ASSISTANCE}),
            fund_rates={
                _ASSISTANCE: FundRate(
                    Decimal("0.01"), Decimal("0.001"), FundRateBase.MONTHLY_PAY
                )
            },
        ),
    )

    assert amounts(result, _ASSISTANCE) == [Decimal("18.23"), Decimal("1.82")]


@pytest.mark.parametrize(
    ("province", "paid", "posted"),
    [
        ("IT-RM", True, ["11.00", "1.10"]),
        ("IT-RM", False, ["16.00"]),
        ("IT-LT", False, []),
        ("IT-MI", False, []),
    ],
    ids=["rome-paid", "rome-omitted", "latina", "milan"],
)
def test_sanimpresa_is_of_rome_and_its_province(
    province: str, posted: list[str], *, paid: bool
) -> None:
    """11.00 with its solidarity, or the element of 11.00 + 5.00."""
    funds = {"ebidim", "fondo_est"} | ({"sanimpresa"} if paid else set())
    result = commercio_run(
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        employer=EmployerProfile(
            headcount=Headcount(20), contractual_funds=frozenset(funds)
        ),
        facts=PeriodFacts(work_province=province),
    )

    assert amounts(result, "sanimpresa") + amounts(result, "allowance_sanimpresa") == [
        Decimal(a) for a in posted
    ]


@pytest.mark.parametrize(
    ("level", "fund", "joined", "hired", "share"),
    [
        ("IV", "fondo_est", date(2026, 3, 1), date(2025, 1, 1), "43.00"),
        ("IV", "fondo_est", date(2025, 1, 1), date(2026, 3, 1), "13.00"),
        ("Q", "quas", date(2025, 1, 1), date(2026, 3, 1), "665.00"),
        ("Q", "quas", date(2025, 1, 1), date(2025, 1, 1), "32.50"),
    ],
    ids=["est-firm-joins", "est-later-hire", "quas-new-quadro", "quas-enrolled"],
)
def test_the_fee_of_the_first_enrolment(
    level: str, fund: str, joined: date, hired: date, share: str
) -> None:
    """March 2026: 30.00 when the firm joins, 340.00 for a new quadro.

    The quadro of 1 March also owes the year at once: 390 x 10 / 12 = 325.00
    of the firm (QuAS regulation 2026 art. 3).
    """
    result = commercio_run(
        ccnl_id="dmo-federdistribuzione",
        level_code=level,
        employment_period=EmploymentPeriod(hired),
        funds_joined_before=frozenset(),
        employer=EmployerProfile(
            headcount=Headcount(20),
            contractual_funds=frozenset({"ebidim", fund}),
            funds_joined_on={fund: joined},
        ),
    )

    assert amounts(result, fund)[0] == Decimal(share)
