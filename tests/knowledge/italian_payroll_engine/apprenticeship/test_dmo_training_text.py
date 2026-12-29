"""DMO arts. 42, 45, 46, 49 and 57: the level and the permits of an apprentice.

Testo Unico of 29 September 2025.

- Art. 57 (PDF p. 25): 36 months for the destinations II to V, 24 for VI.
- Art. 46 cc. 2-3 (p. 24): two levels below in the first half and one in the
  second.  C. 5, for the destination VI: "al settimo livello per la prima metà
  della durata del rapporto di apprendistato", then the sixth.
- Art. 42 c. 2 (p. 23): a suspension "superiore a 30 giorni consecutivi" moves
  "il termine di scadenza".
- Art. 45 c. 2 (p. 24): the permits of art. 141 cc. 3-4 at 50% from half the
  training and in full from its end.
- Art. 49 (p. 24): the apprentices are of the Fondo EST.

June 2026: level VI is 1,019.94 + 519.76 = 1,539.70; level VII 873.22 + 517.51
+ 5.16 = 1,395.89.  An apprentice to level IV hired on 1 April 2023 ends the 36
months on 31 March 2026: in April he is at IV with a scatto, 1,257.46 + 524.22
+ 20.66 = 1,802.34; after 60 days of illness still at V, 1,136.07 + 521.94 +
20.30 = 1,678.31.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_DMO = "dmo-federdistribuzione"


@pytest.mark.parametrize(
    ("months", "pay"),
    [(11, "1395.89"), (12, "1539.70"), (23, "1539.70")],
    ids=["month-12", "month-13", "month-24"],
)
def test_the_sixth_level_is_paid_from_half_the_training(months: int, pay: str) -> None:
    """The seventh level for twelve months, then the sixth."""
    result = commercio_run(
        month=6,
        ccnl_id=_DMO,
        level_code="VI",
        contract_type=Apprentice(months, track="standard_VI"),
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
    )

    assert result.period_gross == Decimal(pay)


@pytest.mark.parametrize(
    ("days", "pay"),
    [((), "1802.34"), ((60,), "1678.31"), ((30,), "1802.34")],
    ids=["none", "60-days", "30-days"],
)
def test_a_long_illness_moves_the_end_of_the_training(
    days: tuple[int, ...], pay: str
) -> None:
    """April 2026, the first month after the 36."""
    result = commercio_run(
        month=4,
        ccnl_id=_DMO,
        level_code="IV",
        contract_type=Apprentice(36, track="standard_II_V", suspension_days=days),
        employment_period=EmploymentPeriod(date(2023, 4, 1), None),
    )

    assert result.period_gross == Decimal(pay)


def test_the_permits_of_an_apprentice() -> None:
    """ROL at 0 then 50%; the ex festività without shares."""
    work = load_ccnl(_DMO).work_rules
    assert work is not None
    assert work.leave_rules is not None
    permits = {p.bucket: p for p in work.leave_rules.permits}

    assert permits[LeaveBucket.ROL].apprentice_shares == (Decimal(0), Decimal("0.5"))
    assert permits[LeaveBucket.EX_FESTIVITA].apprentice_shares is None


def test_the_fondo_est_of_an_apprentice() -> None:
    """13.00 of the employer, 1.30 of solidarity and 2.00 of the worker."""
    result = commercio_run(
        month=6,
        ccnl_id=_DMO,
        level_code="IV",
        contract_type=Apprentice(17, track="standard_II_V"),
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
        employer=EmployerProfile(
            headcount=Headcount(60), contractual_funds=frozenset({"fondo_est"})
        ),
    )

    assert {
        e.entry_id.rsplit("_", 1)[1]: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("fondo_est_")
    } == {"er": Decimal(13), "solidarity": Decimal("1.30"), "emp": Decimal(2)}
