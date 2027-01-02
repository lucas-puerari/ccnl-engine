"""Espero cash contributions and the independently notional public TFR."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PaidAbsenceCashShares,
    PensionFundEnrolment,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("afam-aran")


@pytest.mark.parametrize(
    ("level", "extra", "each"),
    [
        ("OPERATORE", False, "15.24"),
        ("DOCENTE_PRIMA_FASCIA", False, "27.55"),
        ("DOCENTE_PRIMA_FASCIA", True, "25.23"),
        ("RICERCATORE", False, "21.68"),
    ],
)
def test_espero_cash_uses_named_pay_elements(
    level: str, extra: bool, each: str
) -> None:
    """2001 accord art. 11(2) p. 481 and Espero sheet p. 3 n. 4, rates 1%.

    €1,523.83 tabellare, no CIA; €2,523.41 plus €231.28 RPD in
    a regular month and only €2,523.41 in the thirteenth; €2,020.14
    plus €147.72 RPR (the analogous research professional allowance).
    """
    result = commercio_run(
        ccnl_id="afam-aran",
        level_code=level,
        month=12 if extra else 3,
        run=PayrollRun.thirteenth(2026, 12) if extra else None,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        pension_fund=PensionFundEnrolment("ESPERO", Decimal("0.01"), tfr_to_fund=True),
    )
    for account in ("pension_fund_employer", "pension_fund_employee"):
        assert [e.amount for e in result.ledger_entries if e.account == account] == [
            Decimal(each)
        ]


@pytest.mark.parametrize(
    ("level", "each"), [("OPERATORE", "19.05"), ("DOCENTE_PRIMA_FASCIA", "33.86")]
)
def test_espero_counts_the_thirteenth_settled_with_the_last_pay(
    level: str, each: str
) -> None:
    """2001 accord art. 11(2) p. 481 names the thirteenth, whenever it is paid.

    Exit on 31 March after three months: three twelfths of the table pay.
    Operator: 1,523.83 + 380.96 = 1,904.79, 1% is 19.05.  Teacher: 2,523.41
    + 231.28 RPD + 630.85 = 3,385.54, 1% is 33.86.
    """
    result = commercio_run(
        ccnl_id="afam-aran",
        level_code=level,
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 31)),
        pension_fund=PensionFundEnrolment("ESPERO", Decimal("0.01"), tfr_to_fund=True),
    )
    for account in ("pension_fund_employer", "pension_fund_employee"):
        assert [e.amount for e in result.ledger_entries if e.account == account] == [
            Decimal(each)
        ]


@pytest.mark.parametrize(
    ("event", "suspended", "carried", "each"),
    [
        ("illness", False, None, "27.55"),
        ("illness", False, "13.77", "13.77"),
        ("unpaid", True, None, "0"),
        (None, True, None, "0"),
    ],
    ids=[
        "illness-same-pay",
        "illness-carried",
        "unpaid-suspension",
        "member-election",
    ],
)
def test_espero_shares_in_illness_and_while_suspended(
    event: str | None, suspended: bool, carried: str | None, each: str
) -> None:
    """2001 accord arts. 11(3), 13(3), 14(3): AFAM staff are members of the fund.

    2005 art. 60 c. 3 p. 51 takes its amounts from arts. 11 and 16.

    A teacher pays 1% of 2,523.41 + 231.28 RPD = 27.55 in February.

    - Ill from 1 to 30 March, art. 11(3) p. 7: the contribution stays the one
      "versata al fondo nell'ultimo mese solare precedente", 27.55 although
      the RPD is not paid.  Half time in February and full time in March:
      1% of 1,377.35 = 13.77, stated by the employer.
    - Leave without pay, art. 13(3) p. 8, and the choice of the member to
      stop, art. 14(3) p. 9: nothing on either side.
    """
    first, last = date(2026, 3, 1), date(2026, 3, 30)
    events: dict[str | None, tuple[WorkEvent, ...]] = {
        "illness": (SicknessEpisode("illness", first, last),),
        "unpaid": (
            AbsenceEvent(
                first,
                Decimal(78),
                end_date=date(2026, 3, 31),
                no_pay_due=True,
                suspends_accrual=True,
            ),
        ),
        None: (),
    }
    shares = None if carried is None else Decimal(carried)
    result = commercio_run(
        *events[event],
        ccnl_id="afam-aran",
        level_code="DOCENTE_PRIMA_FASCIA",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        pension_fund=PensionFundEnrolment(
            "ESPERO",
            Decimal("0.01"),
            tfr_to_fund=True,
            cash_suspended=suspended,
            paid_absence_cash_shares=(
                None if shares is None else PaidAbsenceCashShares(shares, shares)
            ),
        ),
    )
    for account in ("pension_fund_employer", "pension_fund_employee"):
        assert sum(
            e.amount for e in result.ledger_entries if e.account == account
        ) == Decimal(each)
